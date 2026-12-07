#!/usr/bin/env python3
"""
7COM2008 Wireless Mobile and Cloud Networking - TASK 1
Student ID: 25075044      Assigned UDP port: 5654

Two DI524 access points (WPA2, failMode=standalone) joined by a wired link
(linear topology), and two stations on a Class C private network
(192.168.10.0/24). STA1 moves from the AP1 cell into the AP2 cell between
t=10s and t=20s (min_v=1, max_v=5).

Run:   sudo python3 task1_wifi.py
"""

from mininet.log import setLogLevel, info
from mininet.node import Controller
from mn_wifi.net import Mininet_wifi
from mn_wifi.node import OVSKernelAP
from mn_wifi.cli import CLI

STUDENT_ID = '25075044'          # used as the WPA2 passphrase (8 chars minimum)


def topology():
    net = Mininet_wifi(controller=Controller, accessPoint=OVSKernelAP)

    info('*** Creating access points\n')
    # Channels 1 and 11 do not overlap in the 2.4 GHz band.
    ap1 = net.addAccessPoint('ap1', ssid='VQ-WiFi-AP1', mode='g', channel='1',
                             model='DI524', range=33, position='30,50,0',
                             mac='00:00:00:00:10:01',
                             encrypt='wpa2', passwd=STUDENT_ID,
                             failMode='standalone')
    ap2 = net.addAccessPoint('ap2', ssid='VQ-WiFi-AP2', mode='g', channel='11',
                             model='DI524', range=33, position='80,50,0',
                             mac='00:00:00:00:10:02',
                             encrypt='wpa2', passwd=STUDENT_ID,
                             failMode='standalone')

    info('*** Creating stations (Class C private addresses)\n')
    sta1 = net.addStation('sta1', mac='00:00:00:00:00:01',
                          ip='192.168.10.1/24', position='25,40,0',
                          encrypt='wpa2', passwd=STUDENT_ID,
                          min_v=1, max_v=5)
    udp = net.addStation('udp', mac='00:00:00:00:00:02',
                         ip='192.168.10.2/24', position='90,30,0',
                         encrypt='wpa2', passwd=STUDENT_ID)

    c1 = net.addController('c1')

    info('*** Configuring wifi nodes\n')
    net.configureWifiNodes()

    info('*** Wired link between the APs (linear topology)\n')
    net.addLink(ap1, ap2)

    info('*** Plotting the floor plan\n')
    net.plotGraph(max_x=120, max_y=100)

    info('*** Mobility: STA1 moves from (25,40) to (70,40) between 10s and 20s\n')
    # 45 m in 10 s = 4.5 m/s, which sits inside min_v=1 .. max_v=5
    net.startMobility(time=0, mob_rep=1, reverse=False)
    net.mobility(sta1, 'start', time=10, position='25,40,0')
    net.mobility(sta1, 'stop', time=20, position='70,40,0')
    net.stopMobility(time=21)

    info('*** Starting network\n')
    net.build()
    c1.start()
    ap1.start([c1])
    ap2.start([c1])

    info('\n*** Useful commands:\n'
         '  sta1 iw dev sta1-wlan0 link        (which AP is STA1 on?)\n'
         '  sta1 ping -c 5 udp\n'
         '  xterm sta1 udp\n'
         '  [udp xterm]  iperf -s -u -p 5654 -i 1\n'
         '  [sta1 xterm] iperf -c 192.168.10.2 -u -b 10M -t 120 -p 5654 -i 1\n\n')
    CLI(net)

    info('*** Stopping network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    topology()
