description = 'kappa goniometer'
group = 'lowlevel'

tango_base = 'tango://lauectrl.laue.frm2.tum.de:10000/laue/hubermc9300/'

devices = dict(
    twotheta = device('nicos.devices.entangle.Motor',
        description = 'two-theta angle',
        tangodevice = tango_base + 'twotheta',
        # abslimits = (-1, 181),
        fmtstr = '%.3f'
    ),
    omega = device('nicos.devices.entangle.Motor',
        description = 'omega angle',
        tangodevice = tango_base + 'omega',
        # abslimits = (-180, 180),
        fmtstr = '%.3f'
    ),
    kappa = device('nicos.devices.entangle.Motor',
        description = 'kappa angle',
        tangodevice = tango_base + 'kappa',
        # abslimits = (-180, 180),
        fmtstr = '%.3f'
    ),
    phi = device('nicos.devices.entangle.Motor',
        description = 'phi angle',
        tangodevice = tango_base + 'phi',
        # abslimits = (-360, 360),
        fmtstr = '%.3f'
    ),
    stx = device('nicos.devices.entangle.Motor',
        description = 'sample x translation',
        tangodevice = tango_base + 'samplex',
        # abslimits = (-25, 25),
        fmtstr = '%.3f'
    ),
    sty = device('nicos.devices.entangle.Motor',
        description = 'sample y translation',
        tangodevice = tango_base + 'sampley',
        # abslimits = (-25, 25),
        fmtstr = '%.3f'
    ),
    stz = device('nicos.devices.entangle.Motor',
        description = 'sample z translation',
        tangodevice = tango_base + 'samplez',
        # abslimits = (-12, 25),
        fmtstr = '%.3f'
    ),
    detz = device('nicos.devices.entangle.Motor',
        description = 'detector position',
        tangodevice = tango_base + 'detz',
        # abslimits = (100, 250),
        fmtstr = '%.3f'
    ),
    gonio = device('nicos_mlz.laue.devices.kappagon.KappaGon',
        description = 'Full goniometer',
        ttheta = 'twotheta',
        omega = 'omega',
        kappa = 'kappa',
        phi = 'phi',
        dx = 'detz',
        unit = '',
        fmtstr = '%r'
    ),
)
