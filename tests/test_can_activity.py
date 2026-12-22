import struct
import unittest
from can_activity import check_link, data_frame

LINK = '3: can0: <NOARP,UP,LOWER_UP> mtu 16\n    link/can\n    can <LISTEN-ONLY> state ERROR-ACTIVE restart-ms 0'

class ActivityTests(unittest.TestCase):
    def test_silent(self):
        self.assertEqual(check_link('can0', LINK), 'listen-only')
    def test_virtual(self):
        self.assertEqual(check_link('vcan0', '4: vcan0: <NOARP,UP> mtu 72\n    link/can\n    vcan '), 'virtual')
    def test_rejections(self):
        for details in ('', LINK.replace('UP,',''), LINK.replace('LISTEN-ONLY','LOOPBACK'),
                        LINK.replace('LISTEN-ONLY','LISTEN-ONLY,FD'), LINK.replace('ERROR-ACTIVE','BUS-OFF'),
                        LINK.replace('can0','can1'), LINK.replace('link/can','link/ether')):
            with self.assertRaises(ValueError):
                check_link('can0',details)
    def test_frame_filter(self):
        for ident,dlc,expected in [(0,8,True),(0x80000000,1,True),(0x40000000,0,False),(0x20000000,8,False),(1,9,False)]:
            self.assertEqual(data_frame(struct.pack('=IB11x',ident,dlc)),expected)
        self.assertFalse(data_frame(bytes(72)))
