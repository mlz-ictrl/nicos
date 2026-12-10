description = 'PGAA detectors'

group = 'lowlevel'

tango_host = 'tango://pgaahw.pgaa.frm2.tum.de:10000/PGAA/MCA/'

devices = dict(
    _35p = device('nicos_mlz.pgaa.devices.dspec.DSPec',
        description = '35%',
        tangodevice = tango_host + '35',
        prefix = 'P',
        maxage = None,
        pollinterval = None,
        gates = ['shutter'],
        enablevalues = ['open'],
        disablevalues = ['closed'],
    ),
    LEGe = device('nicos_mlz.pgaa.devices.dspec.DSPec',
        description = 'low energy germanium detector',
        tangodevice = tango_host + 'LEGe',
        prefix = 'L',
        maxage = None,
        pollinterval = None,
        gates = ['shutter'],
        enablevalues = ['open'],
        disablevalues = ['closed'],
    ),
)
