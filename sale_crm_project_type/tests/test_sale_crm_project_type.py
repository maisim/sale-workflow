# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestSaleCrmProjectType(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.other_company = cls.env["res.company"].create({"name": "Company B"})
        cls.partner = cls.env["res.partner"].create(
            {"name": "Classification Customer", "is_company": True}
        )
        cls.project_type = cls.env["project.type"].create(
            {"name": "Type A", "company_id": cls.company.id}
        )
        cls.other_project_type = cls.env["project.type"].create(
            {"name": "Type B", "company_id": cls.other_company.id}
        )
        cls.task_only_type = cls.env["project.type"].create(
            {
                "name": "Task Type",
                "company_id": cls.company.id,
                "project_ok": False,
                "task_ok": True,
            }
        )
        cls.manager = new_test_user(
            cls.env,
            login="classification_type_manager",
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

    def test_opportunity_type_is_company_scoped_and_project_ready(self):
        lead = self._new_opportunity(
            project_type_ids=[(6, 0, [self.project_type.id])],
        )
        self.assertEqual(lead.project_type_ids, self.project_type)
        with self.assertRaises(ValidationError):
            lead.write({"project_type_ids": [(6, 0, [self.other_project_type.id])]})
        with self.assertRaises(ValidationError):
            lead.write({"project_type_ids": [(6, 0, [self.task_only_type.id])]})

    def test_quotation_copies_and_keeps_editable_type(self):
        lead = self._new_opportunity(
            project_type_ids=[(6, 0, [self.project_type.id])],
        )
        context = lead._prepare_opportunity_quotation_context()
        self.assertEqual(
            context["default_project_type_ids"], [(6, 0, [self.project_type.id])]
        )
        order = self.env["sale.order"].create(
            {
                "partner_id": self.partner.id,
                "company_id": self.company.id,
                "opportunity_id": lead.id,
            }
        )
        self.assertEqual(order.project_type_ids, self.project_type)
        other_type = self.env["project.type"].create(
            {"name": "Type C", "company_id": self.company.id}
        )
        order.write({"project_type_ids": [(6, 0, [other_type.id])]})
        self.assertEqual(order.project_type_ids, other_type)

    def test_required_setting_keeps_historical_records_writable(self):
        lead = self._new_opportunity()
        self.company.write({"project_type_required": True})
        with self.assertRaises(ValidationError):
            self._new_opportunity(name="Missing type")
        with self.assertRaises(ValidationError):
            lead.write({"project_type_ids": [(6, 0, [])]})
        lead.write({"name": "Historical rename"})
        self.assertFalse(lead.project_type_ids)
        lead.write({"project_type_ids": [(6, 0, [self.project_type.id])]})
        with self.assertRaises(ValidationError):
            lead.write({"project_type_ids": [(6, 0, [])]})
