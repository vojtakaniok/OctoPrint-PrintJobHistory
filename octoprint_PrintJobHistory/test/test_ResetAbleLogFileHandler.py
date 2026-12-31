# coding=utf-8
from __future__ import absolute_import

import logging
import os
import shutil
import tempfile
import unittest

from octoprint_PrintJobHistory.common.ResetAbleLogFileHandler import ResetAbleLogFileHandler

LOGGER_NAME = "octoprint.plugins.PrintJobHistory"


class ResetAbleLogFileHandlerTest(unittest.TestCase):

	def setUp(self):
		self.folder = tempfile.mkdtemp()
		self.filename = os.path.join(self.folder, "plugin_PrintJobHistory_singlePrintJob.log")
		self.handler = ResetAbleLogFileHandler(self.filename, LOGGER_NAME)
		self.handler.setFormatter(logging.Formatter("%(message)s"))
		self.logger = logging.getLogger(LOGGER_NAME)
		self.logger.setLevel(logging.INFO)
		self.logger.addHandler(self.handler)

	def tearDown(self):
		self.logger.removeHandler(self.handler)
		self.handler.close()
		shutil.rmtree(self.folder)

	def capturePrintJob(self, name):
		self.handler.resetLog()
		self.handler.startLogging()
		self.logger.info("PrintJob '%s' started!", name)
		self.logger.info("PrintJob finished!")
		self.handler.stopLogging()
		return self.handler.readLogContent()

	def test_each_print_job_gets_its_own_log(self):
		for name in ("first.gcode", "second.gcode", "third.gcode"):
			self.assertEqual(self.capturePrintJob(name), "PrintJob '%s' started!\nPrintJob finished!\n" % name)

	def test_log_file_deleted_between_print_jobs(self):
		self.capturePrintJob("first.gcode")
		os.remove(self.filename)

		self.assertEqual(self.capturePrintJob("second.gcode"), "PrintJob 'second.gcode' started!\nPrintJob finished!\n")

	def test_log_file_deleted_during_a_print_job(self):
		self.handler.resetLog()
		self.handler.startLogging()
		self.handler.stopLogging()
		self.handler.close()
		os.remove(self.filename)

		self.assertEqual(self.handler.readLogContent(), "")

	def test_nothing_is_written_outside_a_print_job(self):
		self.capturePrintJob("first.gcode")
		self.logger.info("between print jobs")

		self.assertNotIn("between print jobs", self.handler.readLogContent())


if __name__ == "__main__":
	unittest.main()
