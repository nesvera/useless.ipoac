#!/usr/bin/env python
# -*- coding: utf-8 -*-

# (c) 2025, Daniel Nesvera <daninesvera@gmail.com>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

__metaclass__ = type


DOCUMENTATION = r"""
name: ipoac
short_description: This connection plugin allows Ansible to execute tasks on managed nodes through IPoAC.
description:
  - Run commands or put/fetch files on any managed node.
author:
  - Daniel Nesvera (@nesvera)
notes:
  - Plugin will check file size for put, and fetch tasks. The limit is 100Mb.
  - The inventory variable interpreter_python must be configured to "/usr/bin/python3".
  - Profile execution may hang if interpreter_python is not defined.
options:
  carrier_method:
    description:
      - Method used to send and receive letters.
    default: "pigeon"
    type: string
    vars:
      - name: ansible_ipoac_carrier_method
    env:
      - name: IPOAC_CARRIER_METHOD
"""

EXAMPLES = r"""
# example shell_commands.yml
---
- name: Execute shell command on a managed node
  hosts: station_alpha
  gather_facts: no
  tasks:
  - name: Shell command
    shell: uptime -p
"""

import os
import socket

from typing import Tuple

from ansible.errors import (
    AnsibleError,
    AnsibleFileNotFound,
)
from ansible.module_utils._text import to_bytes, to_text
from ansible.plugins.connection import ConnectionBase
from ansible.utils.display import Display

from ansible_collections.useless.ipoac.plugins.utils.types import StringError
from ansible_collections.useless.ipoac.plugins.utils.jinja_templates import (
    render_exec_command,
    render_put_file,
    render_fetch_file,
)

from ansible_collections.useless.ipoac.plugins.utils.utils import (
    read_file,
    write_file,
    encode_base64,
    decode_base64,
    compress_file,
    extract_file,
)

display = Display()


class Connection(ConnectionBase):
    """Plugin to create a transport method between Ansible and managed nodes through IPoAC."""

    transport = "useless.ipoac.ipoac"
    has_pipelining = False
    filename_inside_zip = (
        "original-file"  # name of important file located inside compressed file
    )

    def _log_info(self, message: str) -> None:
        """Log information."""
        display.v(
            f"IPoAC connection - Sender: {self.sender} - Recipient: {self.recipient} - {message}."
        )

    def _log_warning(self, message: str) -> None:
        """Log warning."""
        display.warning(
            f"IPoAC connection - Sender: {self.sender} - Recipient: {self.recipient} - {message}."
        )

    def __init__(self, *args, **kwargs) -> None:
        """Initialize IPoAC connection plugin."""
        super(Connection, self).__init__(*args, **kwargs)
        self._api_session = None

        self.sender = None
        self.recipient = None

        self.server_socket_addr = None
        self.server_socket_client = None

        self._log_info("IPoAC - [__init__ override]")

    def _wrapper_exec_command(self, cmd: str) -> str:
        """Wrap Ansible command inside a bash command that will be executed by managed node."""
        letter_content, err = render_exec_command(cmd)
        if err:
            raise AnsibleError(f"Failed to execute command. Error: {err}.")

        return letter_content

    def _process_put_file(self, data: str) -> str:
        """Compress file and convert it to base64 reducing its size."""
        file_zip, err = compress_file(data, self.filename_inside_zip)
        if err:
            raise AnsibleError(f"Failed to compress file. Error: {err}.")

        file_base64, err = encode_base64(file_zip)
        if err:
            raise AnsibleError(f"Failed to encode file. Error: {err}.")

        file_base64 = file_base64.decode("utf-8")
        return file_base64

    def _process_fetch_file(self, data: str) -> str:
        """ """
        decoded_file, err = decode_base64(data.encode())
        if err:
            raise AnsibleError(f"Failed to decode file. Error: {err}.")

        file_content, err = extract_file(decoded_file, self.filename_inside_zip)
        if err:
            raise AnsibleError(f"Failed to extract file. Error: {err}.")

        return file_content

    def _wrapper_put_file(self, file_content: str, out_path: str) -> str:
        """ """
        letter_content, err = render_put_file(
            out_path, file_content, self.filename_inside_zip
        )
        if err:
            raise AnsibleError(f"Failed to render put file profile. Error: {err}.")

        return letter_content

    def _wrapper_fetch_file(self, in_path: str) -> str:
        """ """
        letter_content, err = render_fetch_file(
            in_path, self.filename_inside_zip, self.max_file_size_fetch_file
        )
        if err:
            raise AnsibleError(f"Failed to render fetch file profile. Error: {err}.")

        return letter_content

    def _send_letter_udp(self, content: str) -> StringError:
        """
        This method is used to test the communication plugin locally through unix socket.
        You must run the managed_node_server_udp provided under etc folder.
        """
        content = to_bytes(content)
        max_size = 65000

        self.server_socket_client.sendto(
            str(len(content)).encode("utf-8"), self.server_socket_addr
        )

        msg_index = 0
        msg_count = 0
        while True:
            msg_size = min(len(content), max_size)
            msg_content = content[msg_index : (msg_index + msg_size)]

            self._log_info(f"sending: {len(msg_content)}")

            msg_count += self.server_socket_client.sendto(
                msg_content, self.server_socket_addr
            )
            msg_index += msg_size

            if msg_index >= len(content):
                break

        try:
            data, _ = self.server_socket_client.recvfrom(65535)
        except socket.timeout:
            self._log_info(f"Timeout wait response from managed node.")
            return (None, "Timeout")

        return (data, None)

    def _send_letter(self, content: str) -> StringError:
        return self._send_letter_udp(content)

    def _connect(self) -> ConnectionBase:
        """
        Ansible connection override function responsible to establish tunnel from local to host.
        The transportation method for IPoAC does not have active sessions, but it is necessary to configure printer and scanner.
        """
        self._log_info("IPoAC - [connect override]")

        # UDP communication via unix socket is used for testing locally
        if True:
            self.server_socket_addr = ("127.0.0.1", 56565)
            self.server_socket_client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.server_socket_client.settimeout(10)

        return

    def exec_command(
        self, cmd: str, in_data: bytes = None, sudoable: bool = True
    ) -> Tuple[bool, str, str]:
        """Ansible connection override function responsible to execute commands on host.
        Commands created by Ansible will be wrapped on a letter that can be carried by a pigeon.
        """
        super(Connection, self).exec_command(cmd, in_data=in_data, sudoable=sudoable)
        self._log_info("IPoAC - [exec_command override]")

        cmd = to_text(cmd)
        letter_content = self._wrapper_exec_command(cmd)

        letter_response, err = self._send_letter(letter_content)

        if err:
            return (1, b"", to_bytes(err))

        return (0, to_bytes(letter_response), b"")

    def put_file(self, in_path: str, out_path: str) -> None:
        """Ansible connection override function responsible to transfer file from local to managed node.
        Files are compressed, converted to base64, and then wrapped in script profile that is executed on
        managed node.
        Once executed in the managed node, the script will decode, extract the files, and then write to host path.
        """
        super(Connection, self).put_file(in_path, out_path)
        self._log_info("IPoAC - [put_file override]")

        if not os.path.exists(to_bytes(in_path, errors="surrogate_or_strict")):
            raise AnsibleFileNotFound(
                f"File or module does not exist. Path: {in_path}."
            )

        file_content, err = read_file(in_path)
        if err:
            raise AnsibleError(f"Failed to read file. Path: {in_path}. Error: {err}.")

        self._log_info(f"IPoAC - put_file - file content: {file_content}")

        # Zip file content and encode to base64
        file_content = self._process_put_file(file_content)

        letter_content = self._wrapper_put_file(file_content, out_path)
        # self._log_info(f"IPoAC - put_file - wrapped content: {file_content}")

        letter_response, err = self._send_letter(letter_content)

        self._log_info(f"IPoAC - put_file - letter response: {letter_response}")

    def fetch_file(self, in_path: str, out_path: str) -> None:
        """Transfer file from host to local.
        A script is used to fetch file from host.
        Once executed in the host, the script will read the file, compress it, convert to base64 and write to stdout.
        The stdout will be read by Ansible once the job is finished. The content of stdout will be decoded from base64,
        extracted, and then write to local path."""
        super(Connection, self).fetch_file(in_path, out_path)
        self._log_info("IPoAC - [fetch_file override]")

        # TODO - TBD
        return

    def close(self) -> None:
        """Close tunnel to host"""
        self._log_info("IPoAC - [close override]")
        return

    def reset(self) -> None:
        """Reset communication to managed node"""
        # TODO - not sure what is a reset for pigeons
        self._log_info("IPoAC - [reset override]")
        self.close()
        self._connect()
