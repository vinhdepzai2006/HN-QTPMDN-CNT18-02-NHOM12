from odoo import api, models
from odoo.exceptions import ValidationError


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    @api.constrains('barcode')
    def _check_attendance_badge_employee_active(self):
        """Only assign a new attendance badge to a currently active employee.

        Keeping the constraint on ``barcode`` (rather than ``active``) allows
        archiving an employee without deleting their historical badge value.
        """
        for employee in self:
            if employee.barcode and not employee.active:
                raise ValidationError(self.env._(
                    'Chỉ được gán mã thẻ chấm công cho nhân viên đang làm việc.'
                ))
