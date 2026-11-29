import unittest

from services.project_operations import ProjectBusy, project_operation


class ProjectOperationTests(unittest.TestCase):
    def test_rejects_overlapping_operation_for_same_project(self):
        with project_operation("project-a"):
            with self.assertRaises(ProjectBusy):
                with project_operation("project-a"):
                    pass

    def test_allows_operations_for_different_projects(self):
        with project_operation("project-a"):
            with project_operation("project-b"):
                pass

    def test_releases_project_after_operation_raises(self):
        with self.assertRaises(RuntimeError):
            with project_operation("project-a"):
                raise RuntimeError("simulated processing failure")

        with project_operation("project-a"):
            pass


if __name__ == "__main__":
    unittest.main()
