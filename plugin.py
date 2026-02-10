#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
    plugins.plugin.py
"""

import logging

from junk_cleaner.lib import tools


logger = logging.getLogger("Unmanic.Plugin.junk_cleaner")


def on_library_management_file_test(data, file_metadata=None):
    """
    Runner function - enables additional actions during the library management file tests.
    """
    abspath = data.get('path')
    cleanup_target = tools.resolve_cleanup_target(abspath)
    if not cleanup_target:
        return

    data['add_file_to_pending_tasks'] = True
    logger.debug(
        "Path '%s' matched junk rule '%s'. Cleanup target: '%s'",
        abspath,
        cleanup_target.get('reason'),
        cleanup_target.get('path'),
    )


def on_worker_process(data, file_metadata=None):
    """
    Runner function - enables additional configured processing jobs during the worker stages of a task.
    """
    data['exec_command'] = []
    data['repeat'] = False

    worker_log = data.get('worker_log')
    abspath = data.get('file_in')

    cleanup_target = tools.resolve_cleanup_target(abspath)
    if not cleanup_target:
        tools.append_worker_log(worker_log, "Skipping non-junk path: {}".format(abspath), logger)
        return

    cleanup_command = tools.build_cleanup_command(cleanup_target)
    if not cleanup_command:
        tools.append_worker_log(worker_log, "Unable to build cleanup command for: {}".format(abspath), logger)
        return

    data['exec_command'] = cleanup_command
    tools.append_worker_log(
        worker_log,
        "Cleaning '{}' by rule '{}'".format(cleanup_target.get('path'), cleanup_target.get('reason')),
        logger,
    )
