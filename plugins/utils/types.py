#!/usr/bin/env python
# -*- coding: utf-8 -*-

# (c) 2025, Daniel Nesvera <daninesvera@gmail.com>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

__metaclass__ = type

from typing import List, Dict, Union, Tuple, Any

StringError = Union[Tuple[str, None], Tuple[Any, str]]
BytesError = Union[Tuple[bytes, None], Tuple[Any, str]]
BooleanError = Union[Tuple[bool, None], Tuple[bool, str]]
DictError = Union[Tuple[Dict, None], Tuple[None, str]]
ListDictError = Union[Tuple[List[Dict], None], Tuple[None, str]]