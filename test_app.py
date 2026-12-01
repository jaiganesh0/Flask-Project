"""Automated tests for the Task Manager. Run: python -m unittest test_app -v"""
import os
import tempfile
import unittest

import app as task_app


class TaskManagerTests(unittest.TestCase):
    def setUp(self):
        # use a temporary JSON file so real data is never touched
        self.tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self.tmp.close()
        os.remove(self.tmp.name)
        task_app.DATA_FILE = self.tmp.name
        task_app.app.config["TESTING"] = True
        self.client = task_app.app.test_client()

    def tearDown(self):
        if os.path.exists(self.tmp.name):
            os.remove(self.tmp.name)

    def add(self, title="Learn Flask", **extra):
        data = {"title": title, "description": "demo", "priority": "High", "status": "Pending", "due_date": "2026-12-20"}
        data.update(extra)
        return self.client.post("/add", data=data, follow_redirects=True)

    def test_home_page_loads(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_create_task(self):
        r = self.add()
        self.assertIn(b"Task added successfully", r.data)
        self.assertIn(b"Learn Flask", r.data)

    def test_empty_title_rejected(self):
        r = self.add(title="  ")
        self.assertIn(b"Title is required", r.data)
        self.assertEqual(len(task_app.load_tasks()), 0)

    def test_update_task(self):
        self.add()
        r = self.client.post("/edit/1", data={"title": "Learn Flask deeply", "description": "", "priority": "Low",
                                              "status": "In Progress", "due_date": ""}, follow_redirects=True)
        self.assertIn(b"Task updated successfully", r.data)
        self.assertEqual(task_app.load_tasks()[0]["title"], "Learn Flask deeply")

    def test_complete_and_delete(self):
        self.add()
        self.client.post("/complete/1")
        self.assertEqual(task_app.load_tasks()[0]["status"], "Completed")
        r = self.client.post("/delete/1", follow_redirects=True)
        self.assertIn(b"Task deleted", r.data)
        self.assertEqual(task_app.load_tasks(), [])

    def test_search_and_filter(self):
        self.add("Write report")
        self.add("Fix bug", status="Completed")
        self.assertIn(b"Write report", self.client.get("/?q=report").data)
        self.assertNotIn(b"Write report", self.client.get("/?status=Completed").data)

    def test_delete_requires_post(self):
        self.assertEqual(self.client.get("/delete/1").status_code, 405)

    def test_404_page(self):
        self.assertEqual(self.client.get("/nope").status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
