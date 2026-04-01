#!/usr/bin/env python
# -*- coding: utf-8 -*-

# (c) 2025, Daniel Nesvera <daninesvera@gmail.com>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

__metaclass__ = type

import base64
import zipfile
from io import BytesIO

from ansible_collections.useless.ipoac.plugins.utils.types import (
    BooleanError,
    BytesError,
)


def read_file(in_path: str) -> BytesError:
    data = b""
    try:
        with open(in_path, "rb") as f:
            data = f.read()
        return data, None
    except Exception as err:
        return None, f"Failed to read file {in_path}. Error: {err}"


def write_file(out_path: str, data: str) -> BooleanError:
    try:
        with open(out_path, "wb") as f:
            f.write(data)
        return True, None
    except Exception as err:
        return None, f"Failed to write file {out_path}. Error: {err}"


def encode_base64(data: bytes) -> BytesError:
    enc_data = b""
    try:
        enc_data = base64.b64encode(data)

    except Exception as err:
        return None, f"Failed to encode data. Error: {err}"

    return enc_data, None


def decode_base64(data: bytes) -> BytesError:
    dec_data = b""
    try:
        dec_data = base64.b64decode(data)
    except Exception as err:
        return None, f"Failed to decode data. Error: {err}"

    return dec_data, None


def compress_file(data: str, filename: str) -> BytesError:
    zipped_str = b""
    mem_zip = BytesIO()
    try:
        with zipfile.ZipFile(mem_zip, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(filename, data)
        zipped_str = mem_zip.getvalue()
    except Exception as err:
        return None, f"Failed do compress data. Error: {err}"

    return zipped_str, None


def extract_file(data: str, filename: str) -> BytesError:
    mem_zip = BytesIO(data)
    mem_file = b""
    try:
        with zipfile.ZipFile(mem_zip, mode="r", compression=zipfile.ZIP_DEFLATED) as zf:
            with zf.open(filename) as myfile:
                mem_file = myfile.read()
    except Exception as err:
        return None, f"Failed to extract data. Error: {err}"

    return mem_file, None
