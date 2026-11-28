# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, new_test_user


class TestUrlAccess(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.reader = new_test_user(
            cls.env, login="url_reader", groups="base.group_user"
        )
        cls.editor = new_test_user(
            cls.env,
            login="url_editor",
            groups="base.group_user,base_url.group_edit_url",
        )
        cls.url = cls.env["url.url"].create(
            {"key": "a-key", "lang_id": cls.env.ref("base.lang_en").id}
        )

    def test_user_can_only_read(self):
        url = self.url.with_user(self.reader)
        self.assertEqual(url.key, "a-key")
        with self.assertRaises(AccessError):
            url.write({"key": "other"})
        with self.assertRaises(AccessError):
            url.copy({"key": "other"})
        with self.assertRaises(AccessError):
            url.unlink()

    def test_editor_can_edit(self):
        url = self.url.with_user(self.editor)
        url.write({"key": "other"})
        copy = url.copy({"key": "copy"})
        self.assertEqual(copy.key, "copy")
        copy.unlink()
        url.unlink()
        self.assertFalse(self.url.exists())
