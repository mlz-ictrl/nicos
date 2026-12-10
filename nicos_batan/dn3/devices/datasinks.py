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
#   Jens Krüger <jens.krueger@frm2.tum.de>
#
# *****************************************************************************

"""DN3 specific file format(s)."""

from nicos.core import Override, setof
from nicos.core.constants import POINT
from nicos.devices.datasinks.image import ImageSink, SingleFileSinkHandler


class DN3FileHandler(SingleFileSinkHandler):
    """Handler for the CaressHistogram data sink."""

    filetype = 'caresshistogram'

    def __init__(self, sink, dataset, detector):
        SingleFileSinkHandler.__init__(self, sink, dataset, detector)

    def writeHeader(self, fp, metainfo, image):
        pass

    def writeData(self, fp, image):
        _metainfo = self.dataset.metainfo
        detectors = self.sink.detectors
        detector = detectors[0] if detectors else 'adet'
        _resosteps = _metainfo[detector, 'resosteps'][0]
        _range = _metainfo[detector, 'range'][0]
        _stepsize = _range / _resosteps
        _startpos = _metainfo[detector, '_startpos'][0]
        _start = _startpos - (_resosteps - 1) * _stepsize
        fp.write(b'position\tcounts\n')
        for i, v in enumerate(image):
            _pos = _start + i * _stepsize
            fp.write(('%.2f\t%d\n' % (_pos, v.sum())).encode())

        fp.flush()


class DN3Sink(ImageSink):
    """Data sink for the DN3 specific data file format.

    The counts of neutrons in each tube will be written in respect to the angle
    of the tube at measurement time.
    """

    parameter_overrides = {
        'filenametemplate': Override(mandatory=False, settable=False,
                                     userparam=False,
                                     default=['%(proposal)s_'
                                              '%(pointcounter)07d.dat']),
        'settypes': Override(type=setof(POINT), default=[POINT]),
    }

    handlerclass = DN3FileHandler

    def isActiveForArray(self, arraydesc):
        return len(arraydesc.shape) == 2
