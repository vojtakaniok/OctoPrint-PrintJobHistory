# coding=utf-8
from __future__ import absolute_import

import io
import logging
import os


class ResetAbleLogFileHandler(logging.FileHandler):

	def __init__(self, filename, loggerNameToCapture):
		logging.FileHandler.__init__(self, filename)

		self.loggingStarted = False
		self.loggerNameToCapture = loggerNameToCapture

	# def assignLoggerNameToCapture(self, loggerNameToCapture):
	# 	self.loggerNameToCapture = loggerNameToCapture

	def emit(self, record):
		if (self.loggingStarted):
			name = record.name  # octoprint.plugins.SpoolManager
			if (name.startswith(self.loggerNameToCapture)):
				# super(logging.FileHandler, self).emit(record)
				logging.FileHandler.emit(self, record)

	def startLogging(self):
		self.loggingStarted = True

	def stopLogging(self):
		self.loggingStarted = False

	def resetLog(self):
		# Empty the file instead of deleting it. If the file has gone missing
		# (deleted from the logs folder, for example), deleting it raised
		# FileNotFoundError and the print job was never captured, at every
		# print start until OctoPrint was restarted.
		self.acquire()
		try:
			self.close()
			with io.open(self.baseFilename, "w", encoding=self.encoding or "utf-8"):
				pass
		finally:
			self.release()

	def readLogContent(self):
		self.close()
		if not os.path.exists(self.baseFilename):
			return ""
		with io.open(self.baseFilename, encoding=self.encoding or "utf-8", errors="replace") as f:
			return f.read()
