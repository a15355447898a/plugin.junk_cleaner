#!/usr/bin/env python3
# -*- coding:utf-8 -*-

import os


JUNK_DIR_NAME = '__MACOSX'
JUNK_FILE_NAMES_LOWER = {
    '.ds_store',
    'thumbs.db',
    'desktop.ini',
}
JUNK_FILE_PREFIXES = (
    '._',
)


def append_worker_log(worker_log, message, logger=None):
    if isinstance(worker_log, list):
        worker_log.append(message)
    if logger:
        logger.debug(message)


def find_parent_junk_directory(path):
    if not path:
        return ''

    candidate = os.path.normpath(path)
    while candidate and candidate not in ('.', os.sep):
        if os.path.basename(candidate) == JUNK_DIR_NAME:
            return candidate
        parent = os.path.dirname(candidate)
        if parent == candidate:
            break
        candidate = parent
    return ''


def resolve_cleanup_target(path):
    if not path:
        return None

    normalized_path = os.path.normpath(path)
    basename = os.path.basename(normalized_path)
    basename_lower = basename.lower()

    if basename_lower in JUNK_FILE_NAMES_LOWER:
        return {
            "type":   "file",
            "path":   normalized_path,
            "reason": basename,
        }

    for prefix in JUNK_FILE_PREFIXES:
        if basename.startswith(prefix):
            return {
                "type":   "file",
                "path":   normalized_path,
                "reason": "{}*".format(prefix),
            }

    junk_dir = find_parent_junk_directory(normalized_path)
    if junk_dir:
        return {
            "type":   "directory",
            "path":   junk_dir,
            "reason": JUNK_DIR_NAME,
        }

    return None


def build_cleanup_command(cleanup_target):
    if not cleanup_target:
        return []

    cleanup_type = cleanup_target.get('type')
    cleanup_path = cleanup_target.get('path')
    if not cleanup_path:
        return []

    normalized_path = os.path.normpath(cleanup_path)
    if normalized_path in ('', '.', os.sep):
        return []

    if cleanup_type == 'directory':
        return ['rm', '-rf', normalized_path]
    return ['rm', '-f', normalized_path]
