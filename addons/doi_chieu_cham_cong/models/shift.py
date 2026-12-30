from datetime import UTC
from zoneinfo import ZoneInfo

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AttendanceShift(models.Model):
    _name = 'doi.cham.cong.ca'
    _description = 'Ca làm việc để đối chiếu chấm công'
    _order = 'start_datetime, employee_id, id'

    name = fields.Char(string='Mã ca', required=True, index=True)
    employee_id = fields.Many2one(
        'hr.employee', string='Nhân viên', required=True, index=True,
        ondelete='restrict', check_company=True,
    )
    company_id = fields.Many2one(
        'res.company', related='employee_id.company_id', store=True, index=True,
    )
    start_datetime = fields.Datetime(string='Bắt đầu', required=True, index=True)
    end_datetime = fields.Datetime(string='Kết thúc', required=True, index=True)
    shift_date = fields.Date(
        string='Ngày bắt đầu ca', compute='_compute_shift_date', store=True, index=True,
        help='Ngày địa phương của thời điểm bắt đầu ca; ca qua đêm vẫn thuộc ngày này.',
    )

    @api.depends(
        'start_datetime', 'employee_id', 'employee_id.tz',
        'employee_id.user_partner_id.tz', 'employee_id.company_id.tz',
    )
    def _compute_shift_date(self):
        for shift in self:
            if not shift.start_datetime or not shift.employee_id:
                shift.shift_date = False
                continue
            start = fields.Datetime.to_datetime(shift.start_datetime)
            timezone = ZoneInfo(shift.employee_id._get_tz())
            shift.shift_date = start.replace(tzinfo=UTC).astimezone(timezone).date()

    def _lock_employees_for_overlap_check(self):
        employee_ids = sorted(set(self.employee_id.ids))
        if employee_ids:
            # Serialize schedule writes for the same employee so concurrent
            # transactions cannot both pass the overlap check.
            self.env.cr.execute(
                'SELECT id FROM hr_employee WHERE id IN %s ORDER BY id FOR NO KEY UPDATE',
                [tuple(employee_ids)],
            )

    @api.constrains('employee_id', 'start_datetime', 'end_datetime')
    def _check_validity_and_overlaps(self):
        self._lock_employees_for_overlap_check()
        for shift in self:
            if not shift.start_datetime or not shift.end_datetime:
                continue
            if shift.end_datetime <= shift.start_datetime:
                raise ValidationError(self.env._(
                    'Thời điểm kết thúc ca phải sau thời điểm bắt đầu ca.'
                ))

            overlapping_shift = self.search([
                ('employee_id', '=', shift.employee_id.id),
                ('id', '!=', shift.id),
                ('start_datetime', '<', shift.end_datetime),
                ('end_datetime', '>', shift.start_datetime),
            ], limit=1)
            if overlapping_shift:
                raise ValidationError(self.env._(
                    'Ca %(shift)s giao với ca %(other)s của nhân viên %(employee)s. '
                    'Hãy sửa lịch trước khi tiếp tục.',
                    shift=shift.name,
                    other=overlapping_shift.name,
                    employee=shift.employee_id.display_name,
                ))

