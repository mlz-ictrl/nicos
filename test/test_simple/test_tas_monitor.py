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

"""Tests for the TAS order-corrected monitor."""

from unittest import mock

import pytest

from nicos.devices.tas import Wavevector

session_setup = 'tas'


def correct(monitor, ki, counts=100):
    # devices don't allow patching methods on instances
    with mock.patch.object(Wavevector, 'read', return_value=ki):
        return monitor.getReadResult([], [counts], 'final')[0]


def test_mapping(session):
    monitor = session.getDevice('t_mon_c')
    assert correct(monitor, 1.0) == pytest.approx(50)
    assert correct(monitor, 2.0) == pytest.approx(25)
    assert correct(monitor, 4.0) == pytest.approx(100 / 16)
    # between two mapped points, the factor lies between their factors
    res = correct(monitor, 2.5)
    assert 100 / 8 < res < 100 / 4


def test_out_of_range(session):
    # outside of the mapped range, the factor at the nearest edge is used
    monitor = session.getDevice('t_mon_c')
    assert correct(monitor, 0.5) == correct(monitor, 1.0)
    assert correct(monitor, 8.0) == correct(monitor, 4.0)
