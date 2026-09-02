# *****************************************************************************
# NICOS, the Networked Instrument Control System of the MLZ
# Copyright (c) 2009-present by the NICOS contributors (see AUTHORS)
#
# This program is free software; you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free Software
# Foundation; either version 2 of the License, or (at your option) any later
# version.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE.  See the GNU General Public License for more
# details.
#
# You should have received a copy of the GNU General Public License along with
# this program; if not, write to the Free Software Foundation, Inc.,
# 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA
#
# Module authors:
#   Georg Brandl <g.brandl@fz-juelich.de>
#
# *****************************************************************************

"""Utilities to combine and parse user strings."""

from typing import Dict, List

import regex

from nicos import session
from nicos.core.params import mailaddress

r_email = regex.compile(r'<([^<>]*)>')
r_affiliation = regex.compile(r'\((?:[^()]+|(?R))*\)')
r_mail = regex.compile(r"""
# All before the '@'
(?:
    # Either as ASCII characters
    [a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*
    |
    \"(?:
        # Or as quoted string
        # with US-ASCII
        [\x01-\x08\x0b\x0c\x0e-\x1f\x21\x23-\x5b\x5d-\x7f]
        |
        # or masked chars with quoted pairs
        \\\\[\x01-\x09\x0b\x0c\x0e-\x7f])*
    \"
)
@
(?:
    # Domain part
    # Standard domains
    (?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]*[a-z0-9])?
    |
    \[
    # Or IP addresses IPv4 and IPv6
    (?:(?:25[0-5]|2[0-4][0-9]|[01]? [0-9][0-9]?)\.){3}
    (?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?
        |
        [a-z0-9-]*[a-z0-9]:
    (?:[\x01-\x08\x0b\x0c\x0e-\x1f\x21-\x5a\x53-\x7f]|\\[\x01-\x09\x0b\x0c\x0e-\x7f])+)\]
)
""", regex.VERBOSE | regex.IGNORECASE)


def extractUser(text: str) -> Dict[str, str]:
    """Extract user information from a string.

    The string has to have an entry for the email address, optional can be
    given the user name and the affiliation, which has to be enclosed by '()'.

    If no user name is given the routine tries to use all of the string except
    the affiliation as users email address. In case the email address is given
    explicitly, enclosed by '<>' all the content out of the email and
    affiliation will be considered as name. The order of the three components
    is not important, but only one entry for the affiliation is allowed. The
    first wins and the rest will be part of the name.

    """
    s = text.strip()

    # Search first for an email entry like <joe@doe.org>
    email_m = regex.search(r_email, s)
    email = email_m.group(1).strip() if email_m else ''
    if email_m:
        # Remove email entry from string
        s = s[:email_m.span()[0]] + s[email_m.span()[1]:]

    # Search for an affiliation entry like (My facility)
    affiliation_m = regex.findall(r_affiliation, s)
    if len(affiliation_m) > 1:
        session.log.warning('Multiple affiliations found')
    # Take the last found possible "affiliation" since we have/had the typical
    # order name <email> (affilliation). All the others will be added to the
    # name
    affiliation = affiliation_m[-1][1:-1].strip() if affiliation_m else ''
    # Remove facility entry from string
    if affiliation_m:
        s = s.replace(affiliation_m[-1], '')

    # Remaining string should be the name
    name = regex.sub(r'\s+', ' ', s).strip()
    # If no email enclosed by '<>' was found, try to find an entry which is a
    # valid email address and save it and use the rest as name
    if not email:
        mail_m = regex.search(r_mail, s)
        if mail_m:
            email = mail_m.group(0)
            s = s[:mail_m.span()[0]] + s[mail_m.span()[1]:]
            name = regex.sub(r'\s+', ' ', s).strip()

    # Fill the user structure
    try:
        user = {'email': mailaddress(email)}
    except ValueError:
        user = {'email': ''}
        if not name:
            name = email
    if name:
        user['name'] = name
    if affiliation:
        user['affiliation'] = affiliation.strip()
    return user


def combineUsers(users: List[Dict[str, str]]) -> str:
    """Combine user info into a string with known format."""
    res = []
    for user in users:
        info = []
        if name := user.get('name'):
            info.append(name)
        if email := user.get('email'):
            info.append(f'<{email}>')
        if affiliation := user.get('affiliation'):
            info.append(f'({affiliation})')
        res.append(' '.join(info))
    return '; '.join(res)


def splitUsers(users_str: str) -> List[Dict[str, str]]:
    """Split string from the combineUsers() format."""
    return [extractUser(userstr)
            for userstr in users_str.split(';')]
