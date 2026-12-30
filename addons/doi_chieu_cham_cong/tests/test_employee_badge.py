from psycopg2.errors import UniqueViolation

from odoo.exceptions import AccessError, ValidationError
from odoo.tests import new_test_user, tagged
from odoo.tests.common import TransactionCase
from odoo.tools import mute_logger


@tagged('post_install', '-at_install')
class TestEmployeeBadgeProfiles(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.hr_user = new_test_user(
            cls.env,
            login='dcc_badge_hr_user',
            groups='doi_chieu_cham_cong.group_hr_badge_officer',
        )
        cls.regular_user = new_test_user(
            cls.env,
            login='dcc_badge_regular_user',
            groups='base.group_user',
        )
        cls.manager = cls.env['hr.employee'].create({'name': 'DCC Test Manager'})
        cls.employee = cls.env['hr.employee'].create({
            'name': 'DCC Test Employee',
            'parent_id': cls.manager.id,
            'barcode': 'DCC-TEST-01',
        })

    def test_badge_and_direct_manager_are_available_in_profile(self):
        employee = self.employee.with_user(self.hr_user)
        self.assertEqual(employee.barcode, 'DCC-TEST-01')
        self.assertEqual(employee.parent_id, self.manager)

        menu = self.env.ref('doi_chieu_cham_cong.menu_attendance_reconciliation_badges')
        visible_menu_ids = self.env['ir.ui.menu'].with_user(self.hr_user)._visible_menu_ids()
        self.assertIn(menu.id, visible_menu_ids)

    def test_existing_odoo_unique_badge_constraint_is_preserved(self):
        with self.assertRaises(UniqueViolation), mute_logger('odoo.sql_db'):
            with self.env.cr.savepoint():
                self.env['hr.employee'].create({
                    'name': 'DCC Duplicate Badge Employee',
                    'barcode': 'DCC-TEST-01',
                })
                self.env.flush_all()

    def test_new_badge_cannot_be_assigned_to_inactive_employee(self):
        inactive_employee = self.env['hr.employee'].create({
            'name': 'DCC Inactive Employee',
            'active': False,
        })
        with self.assertRaises(ValidationError):
            inactive_employee.write({'barcode': 'DCC-INACTIVE-01'})

    def test_hr_badge_officer_can_open_employee_profiles(self):
        employees = self.env['hr.employee'].with_user(self.hr_user).search([
            ('id', '=', self.employee.id),
            ('active', '=', True),
        ])
        self.assertEqual(employees, self.employee)

    def test_regular_user_cannot_read_badge_or_employee_form(self):
        with self.assertRaises(AccessError):
            self.employee.with_user(self.regular_user).read(['barcode'])

