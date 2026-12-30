from datetime import date

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests import new_test_user, tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestAttendanceShift(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.scheduler = new_test_user(
            cls.env,
            login='dcc_shift_scheduler',
            groups='base.group_user,doi_chieu_cham_cong.group_shift_scheduler',
        )
        cls.employee = cls.env['hr.employee'].create({
            'name': 'DCC Shift Test Employee',
            'tz': 'Asia/Ho_Chi_Minh',
        })

    def _create_night_shift(self, name='CD28', start='2026-04-10 15:00:00', end='2026-04-10 23:00:00'):
        return self.env['doi.cham.cong.ca'].create({
            'name': name,
            'employee_id': self.employee.id,
            'start_datetime': start,
            'end_datetime': end,
        })

    def test_overnight_shift_is_assigned_to_local_start_date(self):
        shift = self._create_night_shift()

        self.assertEqual(shift.shift_date, date(2026, 4, 10))
        shifts_on_start_date = self.env['doi.cham.cong.ca'].search([
            ('employee_id', '=', self.employee.id),
            ('shift_date', '=', date(2026, 4, 10)),
        ])
        shifts_on_following_date = self.env['doi.cham.cong.ca'].search([
            ('employee_id', '=', self.employee.id),
            ('shift_date', '=', date(2026, 4, 11)),
        ])
        self.assertIn(shift, shifts_on_start_date)
        self.assertFalse(shifts_on_following_date)

    def test_overlapping_shifts_for_same_employee_are_rejected(self):
        self._create_night_shift()

        with self.assertRaises(ValidationError):
            self._create_night_shift(
                name='CA-CHONG',
                start='2026-04-10 22:30:00',
                end='2026-04-11 02:00:00',
            )

    def test_adjacent_shifts_for_same_employee_are_allowed(self):
        first_shift = self._create_night_shift()
        adjacent_shift = self._create_night_shift(
            name='CA-SAT-NHAU',
            start='2026-04-10 23:00:00',
            end='2026-04-11 07:00:00',
        )

        self.assertNotEqual(first_shift, adjacent_shift)
        self.assertEqual(adjacent_shift.shift_date, date(2026, 4, 11))

    def test_end_must_be_after_start(self):
        with self.assertRaises(ValidationError):
            self._create_night_shift(
                name='CA-SAI-GIO',
                start='2026-04-10 23:00:00',
                end='2026-04-10 23:00:00',
            )

    def test_scheduler_can_open_shift_calendar_and_manage_shifts(self):
        shift_model = self.env['doi.cham.cong.ca'].with_user(self.scheduler)
        shift = shift_model.create({
            'name': 'CA-SCHEDULER',
            'employee_id': self.employee.id,
            'start_datetime': fields.Datetime.to_datetime('2026-04-10 15:00:00'),
            'end_datetime': fields.Datetime.to_datetime('2026-04-10 23:00:00'),
        })
        menu = self.env.ref('doi_chieu_cham_cong.menu_attendance_reconciliation_shifts')
        menus = self.env['ir.ui.menu'].with_user(self.scheduler).load_menus(False)

        self.assertIn(menu.id, menus)
        self.assertEqual(shift_model.search([('id', '=', shift.id)]), shift)
        shift.write({'name': 'CA-SCHEDULER-EDITED'})
        self.assertEqual(shift.name, 'CA-SCHEDULER-EDITED')
