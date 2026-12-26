# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestSaleCrmProjectPole(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.other_company = cls.env["res.company"].create({"name": "Company B"})
        cls.partner = cls.env["res.partner"].create(
            {"name": "Classification Customer", "is_company": True}
        )
        cls.pole = cls.env["project.pole"].create(
            {"name": "Pole A", "company_id": cls.company.id}
        )
        cls.other_pole = cls.env["project.pole"].create(
            {"name": "Pole B", "company_id": cls.other_company.id}
        )
        cls.manager = new_test_user(
            cls.env,
            login="classification_pole_manager",
            groups="base.group_user,sales_team.group_sale_manager",
            company_id=cls.company.id,
            company_ids=[(6, 0, [cls.company.id])],
        )

    def _new_opportunity(self, **overrides):
        vals = {
            "name": "Classification Opportunity",
            "partner_id": self.partner.id,
            "company_id": self.company.id,
            "user_id": self.manager.id,
        }
        vals.update(overrides)
        return self.env["crm.lead"].create(vals)

    def test_opportunity_poles_are_company_scoped(self):
        lead = self._new_opportunity(
            project_pole_ids=[(6, 0, [self.pole.id])],
        )
        self.assertEqual(lead.project_pole_ids, self.pole)
        with self.assertRaises(ValidationError):
            lead.write({"project_pole_ids": [(6, 0, [self.other_pole.id])]})

    def test_quotation_copies_and_keeps_editable_poles(self):
        lead = self._new_opportunity(
            project_pole_ids=[(6, 0, [self.pole.id])],
        )
        context = lead._prepare_opportunity_quotation_context()
        self.assertEqual(context["default_project_pole_ids"], [(6, 0, [self.pole.id])])
        order = self.env["sale.order"].create(
            {
                "partner_id": self.partner.id,
                "company_id": self.company.id,
                "opportunity_id": lead.id,
            }
        )
        self.assertEqual(order.project_pole_ids, self.pole)
        other_pole = self.env["project.pole"].create(
            {"name": "Pole C", "company_id": self.company.id}
        )
        order.write({"project_pole_ids": [(6, 0, [other_pole.id])]})
        self.assertEqual(order.project_pole_ids, other_pole)

    def test_required_setting_keeps_historical_records_writable(self):
        lead = self._new_opportunity()
        self.company.write({"project_pole_required": True})
        with self.assertRaises(ValidationError):
            self._new_opportunity(name="Missing pole")
        with self.assertRaises(ValidationError):
            lead.write({"project_pole_ids": [(6, 0, [])]})
        lead.write({"name": "Historical rename"})
        self.assertFalse(lead.project_pole_ids)
        lead.write({"project_pole_ids": [(6, 0, [self.pole.id])]})
        with self.assertRaises(ValidationError):
            lead.write({"project_pole_ids": [(6, 0, [])]})
