from plone.app.layout.testing import PLONE_APP_LAYOUT_INTEGRATION_TESTING
from plone.app.layout.users.membersearch import extractCriteriaFromRequest
from plone.app.layout.users.membersearch import MemberSearchForm

import unittest


class TestMemberSearch(unittest.TestCase):
    def test_extract_criteria_from_request(self):
        data = {
            "_authenticator": "ab4731...",
            "form.buttons.search": "Search",
            "form.widgets.something": "any form value",
            "form.widgets.roles-empty-marker": True,
        }

        result = extractCriteriaFromRequest(data)

        self.assertEqual(result, {"something": "any form value"})


class TestMemberSearchBatch(unittest.TestCase):
    layer = PLONE_APP_LAYOUT_INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        self.request = self.layer["request"]

    def test_b_start(self):
        self.request.form["b_start"] = "24"
        view = MemberSearchForm(self.portal, self.request)
        self.assertEqual(view.b_start, 24)

    def test_b_start_missing(self):
        view = MemberSearchForm(self.portal, self.request)
        self.assertEqual(view.b_start, 0)

    def test_b_start_repeated(self):
        """A repeated b_start is a list: the first page."""
        self.request.form["b_start"] = ["12", "24"]
        view = MemberSearchForm(self.portal, self.request)
        self.assertEqual(view.b_start, 0)

    def test_b_start_not_a_number(self):
        self.request.form["b_start"] = "text"
        view = MemberSearchForm(self.portal, self.request)
        self.assertEqual(view.b_start, 0)

    def test_b_start_negative(self):
        self.request.form["b_start"] = "-12"
        view = MemberSearchForm(self.portal, self.request)
        self.assertEqual(view.b_start, 0)
