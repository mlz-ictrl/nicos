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

"""NICOS test lib: Test typed value widgets """


import numpy as np
import pytest

from nicos.core.params import Value, anytype, dictof, dictwith, floatrange, \
    host, intrange, limits, listof, mailaddress, nicosdev, none_or, \
    nonemptylistof, nonzero, oneof, oneof_or, oneofdict, oneofdict_or, setof, \
    tupleof, vec3
from nicos.devices.sxtal.xtal.sxtalcell import SXTalCell, SXTalCellType
from nicos.guisupport.qt import QPushButton, Qt
from nicos.guisupport.typedvalue import AnnotatedWidget, ButtonWidget, \
    CheckWidget, DeviceComboWidget, DictOfWidget, DictWithWidget, EditWidget, \
    ExprWidget, LimitsWidget, ListOfWidget, MissingWidget, MultiWidget, \
    NonzeroWidget, SetOfWidget, SpinBoxWidget, TableWidget, create

from test.test_gui.utils import load_setup

pytest.importorskip('pytestqt')

session_setup = ''


class TestTypedvalue:

    @pytest.mark.parametrize(
        ('typ', 'initvalue', 'inputs', 'minmax', 'result'), [
            (str, 'value', ['text'], None, 'text'),
            (int, 0, [42, 'text'], [0, 100], 42),
            (float, 0, [4.2, 'txt'], None, 4.2),
        ])
    def test_EditWidget(self, qtbot, typ, initvalue, inputs, minmax, result):
        widget = EditWidget(
            None, typ, initvalue, minmax=minmax, allow_enter=True)
        qtbot.addWidget(widget)
        widget.show()

        with qtbot.waitExposed(widget):
            pass

        widget.clear()
        for text in inputs:
            qtbot.keyClicks(widget, str(text))
        assert widget.getValue() == result

    def test_OneOfWidget(self, qtbot):
        typ = oneof(1, 2, 4)
        widget = create(None, typ, 2)
        qtbot.addWidget(widget)
        widget.show()

        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == 2
        widget.setCurrentIndex(0)
        assert widget.getValue() == 1

    def test_OneOf_Or_Widget(self, qtbot):
        typ = oneof_or([1, 2, 4], intrange(0, 50))
        widget = create(None, typ, 2)
        qtbot.addWidget(widget)
        widget.show()

        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == 2
        widget.setCurrentIndex(0)
        assert widget.getValue() == 1

        widget.setCurrentText('42')
        qtbot.keyPress(widget.lineEdit(), Qt.Key.Key_Return)
        assert widget.getValue() == 42

        widget.setCurrentText('')
        qtbot.keyPress(widget.lineEdit(), Qt.Key.Key_Return)

        pytest.raises(ValueError, widget.getValue)

    def test_ButtonWidget(self, qtbot):
        widget = ButtonWidget(None, ['in', 'out'])
        qtbot.addWidget(widget)
        widget.show()

        with qtbot.waitExposed(widget):
            pass

        for i in range(widget.layout().count()):
            w = widget.layout().itemAt(i).widget()
            qtbot.mouseClick(w, Qt.MouseButton.LeftButton)

        assert widget.getValue() == Ellipsis

    def test_SpinboxWidget(self, qtbot):
        widget = SpinBoxWidget(None, 1, [0, 10], allow_enter=True)
        qtbot.addWidget(widget)
        widget.show()

        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == 1

    def test_MissingWidget(self, qtbot):
        widget = MissingWidget(None, 2)
        qtbot.addWidget(widget)
        widget.show()

        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == 2

    def test_ExprWidget(self, qtbot):
        widget = ExprWidget(None, 1, allow_enter=True)
        qtbot.addWidget(widget)
        widget.show()

        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == 1

        widget.clear()
        qtbot.keyClicks(widget, str(2))
        assert widget.getValue() == 2

    @pytest.mark.parametrize('curvalue', [True, False])
    def test_DictWithWidget(self, qtbot, curvalue):
        typ = dictwith(key=bool)

        widget = DictWithWidget(None, typ.convs.keys(), typ.convs.values(),
                                {'key': curvalue}, None, allow_enter=True)
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == {'key': curvalue}

    def test_DictOfWidget(self, qtbot):
        typ = dictof(str, float)

        res = {'blah': 0.1}
        widget = DictOfWidget(None, typ.keyconv, typ.valconv, res,
                              None, allow_enter=True)
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == res

        for i, (k, v) in enumerate((('point', 1), ('slit', 2), ('gisans', 3))):
            qtbot.mouseClick(widget.addBtn, Qt.MouseButton.LeftButton)
            assert widget.getValue() == {**res, **{'': 0.0}}

            widget.items[i + 1]._widgets[0].setText(k)
            assert widget.getValue() == {**res, **{k: 0.0}}

            widget.items[i + 1]._widgets[2].setText(f'{v}')
            assert widget.getValue() == {**res, **{k: v}}

            res.update({k: v})

        # Remove all entries
        for w in widget.frame.children():
            if pb := w.findChildren(QPushButton):
                qtbot.mouseClick(pb[-1], Qt.MouseButton.LeftButton)
        assert not widget.items

    def test_ListOfWidget(self, qtbot):
        typ = listof(str)

        widget = ListOfWidget(None, typ.conv, ('one', 'two', 'three', ), None,
                              allow_enter=True)
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == ['one', 'two', 'three']

        arrow_up = 1
        arrow_down = 2
        delete = 3

        # Last entry move up
        qtbot.mouseClick(
            widget.items[2].layout().itemAt(arrow_up).widget(),
            Qt.MouseButton.LeftButton)
        assert widget.getValue() == ['one', 'three', 'two']

        # Second entry move down
        qtbot.mouseClick(
            widget.items[1].layout().itemAt(arrow_down).widget(),
            Qt.MouseButton.LeftButton)
        assert widget.getValue() == ['one', 'two', 'three']

        # Remove last entry
        qtbot.mouseClick(
            widget.items[2].layout().itemAt(delete).widget(),
            Qt.MouseButton.LeftButton)
        assert widget.getValue() == ['one', 'two']

        # Move last entry down
        qtbot.mouseClick(
            widget.items[1].layout().itemAt(arrow_down).widget(),
            Qt.MouseButton.LeftButton)
        assert widget.getValue() == ['one', 'two']

        # Move first entry up
        qtbot.mouseClick(
            widget.items[0].layout().itemAt(arrow_up).widget(),
            Qt.MouseButton.LeftButton)
        assert widget.getValue() == ['one', 'two']

        # Remove all entries
        for w in widget.frame.children():
            if pb := w.findChildren(QPushButton):
                qtbot.mouseClick(pb[-1], Qt.MouseButton.LeftButton)
        assert not widget.items

    def test_None_In_ListOfWidget(self, qtbot):
        typ = listof(str)
        widget = ListOfWidget(None, typ.conv, (None,), None,
                              allow_enter=True)

        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == ['']

    def test_MultiWidget(self, qtbot):
        typ = tupleof(int, int, int, int, int, int)
        valinfo = [Value('1'), Value('2'), Value('3'), Value('4'), Value('5'),
                   Value('6')]

        widget = MultiWidget(None, typ.types, (0, 1, 2, 4, 8, 16), None,
                             allow_enter=True, valinfo=valinfo)
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == (0, 1, 2, 4, 8, 16)

    def test_LimitsWidget(self, qtbot):
        widget = LimitsWidget(None, limits((1, 10)), None, allow_enter=True)
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == (1, 10)

    def test_SetOfWidget(self, qtbot):
        typ = setof('metadata', 'namespace', 'devlist')

        widget = SetOfWidget(None, typ.vals, {'metadata', 'namespace'}, None)
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == {'metadata', 'namespace'}

        for w in widget.checkboxes:
            w.setCheckState(Qt.CheckState.Checked)
        assert widget.getValue() == {'metadata', 'namespace', 'devlist'}

    @pytest.mark.parametrize('curvalue', [1, None])
    def test_CheckWidget(self, qtbot, curvalue):
        typ = none_or(int)

        widget = CheckWidget(None, typ.conv, curvalue, None)
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == curvalue

        if curvalue is not None:
            widget.checkbox.setCheckState(Qt.CheckState.Unchecked)
            assert widget.getValue() is None

    def test_DeviceComboWidget(self, guiclient, qtbot):
        load_setup(guiclient, 'guitest')
        for device, exist in zip(['device', 'gax'], [False, True]):
            widget = DeviceComboWidget(None, device, guiclient, allow_enter=True)
            qtbot.addWidget(widget)
            widget.show()
            with qtbot.waitExposed(widget):
                pass
            assert widget.getValue() == device
            assert widget.count()
            assert (exist and widget.findText(device) >= 0) or \
                   (not exist and widget.findText(device) == -1)

    @pytest.mark.parametrize('curvalue', [1, 0])
    def test_NonzeroWidget(self, qtbot, curvalue):
        typ = nonzero(float, 1)
        widget = NonzeroWidget(None, typ, curvalue, None)
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass

        assert widget.getValue() == 1

    def test_OneofdictOrWidget(self, qtbot):
        typ = oneofdict_or({'disabled': 1, 'enabled': 0}, intrange(0, 5))
        widget = create(None, typ, 1)
        qtbot.addWidget(widget)
        widget.show()
        assert widget.getValue() == 'disabled'

        widget.setCurrentIndex(1)
        assert widget.getValue() == 'enabled'

        widget.setCurrentText('3')
        assert widget.getValue() == 3

        with qtbot.waitExposed(widget):
            pass

    def test_OneofdictOrTupleWidget(self, qtbot):
        typ = oneofdict_or({'a': (0, 1), 'b': (2, 3)},
                           tupleof(intrange(0, 5), intrange(0, 5)))
        widget = create(None, typ, (2, 3), valinfo=[Value('x'), Value('y')])

        qtbot.addWidget(widget)
        widget.show()
        widget.setFocus()
        assert widget.getValue() == 'b'
        assert not widget._inner.isVisible()

        widget._selector.setCurrentIndex(0)
        assert widget.getValue() == 'a'

        widget._selector.setCurrentIndex(2)
        assert widget._inner.isVisible()
        assert widget.getValue() == (2, 3)
        widget._inner._widgets[0]._inner.setValue(4)
        assert widget.getValue() == (4, 3)

        # a value not in the mapping starts on the "<other value>" entry
        widget = create(None, typ, (1, 1))
        qtbot.addWidget(widget)
        widget.show()
        assert widget._selector.currentIndex() == 2
        assert widget.getValue() == (1, 1)

        with qtbot.waitExposed(widget):
            pass

    @pytest.mark.parametrize(
        ('typ', 'curvalue', 'allow_buttons', 'res'),
        [
            (oneof('in', 'out'), 'in', False, 'in'),
            (oneof('in', 'out'), 'in', True, Ellipsis),
            (tupleof(int, int), (1, 2), False, (1, 2)),
            (limits, (0, 1), False, (0, 1)),
            (floatrange(0, 1), 0, False, 0),
            (floatrange(0, 1), 2, False, 0),  # Test to set default value
            (intrange(0, 1), 0, False, 0),
            (bool, False, False, False),
            (bool, False, True, Ellipsis),
            (setof('metadata', 'namespace', 'devlist'),
                {'metadata', 'namespace'}, False, {'metadata', 'namespace'}),
            (listof(str), ['one', 'two', 'three', ], False,
                ['one', 'two', 'three', ]),
            (nonemptylistof(str), ['one', 'two', 'inifinity'], False,
                ['one', 'two', 'inifinity']),
            (none_or(int), 1, False, 1),
            (none_or(int), None, False, None),
            (float, 1, False, 1),
            (vec3, (1, 1, 1), False, (1, 1, 1)),
            (nicosdev, 'a', False, 'a'),
            (mailaddress, 'nico@nicos-controls.org', False,
                'nico@nicos-controls.org'),
            (host('localhost', 1301), 'localhost:14768', False,
                'localhost:14768'),
            (oneofdict({1: 'disabled', 0: 'enabled'}), 1, False, 'disabled'),
            (oneofdict({1: 'disabled', 0: 'enabled'}), 1, True, Ellipsis),
            (oneofdict({1: 'disabled', 0: 'enabled'}), 'disabled', False,
                'disabled'),
            (oneofdict_or({'disabled': 1, 'enabled': 0}, intrange(0, 5)),
                1, False, 'disabled'),
            (oneofdict_or({'disabled': 1, 'enabled': 0}, intrange(0, 5)),
                3, False, 3),
            (list, [1, 2], False, [1, 2]),
            (list, '', False, []),
            (anytype, 'blah', False, 'blah'),
            (dictof(str, float), {'blah': 0.1}, False, {'blah': 0.1}),
            (dictwith(key=bool), {'key': False}, False, {'key': False}),
            (nonzero(float), 1, False, 1),
            (nonzero(float), 0, False, 1),
        ]
    )
    def test_create(self, qtbot, typ, curvalue, allow_buttons, res):
        widget = create(None, typ, curvalue, allow_buttons=allow_buttons,
                        allow_enter=True)
        assert not isinstance(widget, MissingWidget)
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass
        assert widget.getValue() == res

    def test_create_SXTalCell(self, qtbot):
        widget = create(None, SXTalCellType, SXTalCell.fromabc(5))

        assert isinstance(widget, TableWidget)
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass

        assert np.equal(widget.getValue(),
                        np.array([[0.2, 0.0, 0.0],
                                  [0.0, 0.2, 0.0],
                                  [0.0, 0.0, 0.2]])).all()

    @pytest.mark.parametrize(('typ', 'curvalue'),
                             [
                                 (np.array, []),
                                 (int, {}),
                             ])
    def test_create_fails(self, qtbot, typ, curvalue):
        widget = create(None, typ, curvalue)
        assert isinstance(widget, MissingWidget)

    def test_create_annotated_via_unit(self, qtbot):
        widget = create(None, floatrange(0, 1), 0, unit='au')
        assert isinstance(widget, AnnotatedWidget)

        # Test setFocus method as well
        qtbot.addWidget(widget)
        widget.show()
        with qtbot.waitExposed(widget):
            pass
        widget.setFocus()
