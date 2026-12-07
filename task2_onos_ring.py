#!/usr/bin/env python3
"""
7COM2008 Wireless Mobile and Cloud Networking - TASK 2
Student ID: 25075044   TCP pair: client H5 -> Server 1, port 1198

Campus network for the old building (Lecture Rooms A-D), the new building
(Lecture Rooms E-F) and the Server Room. One switch per room, the seven
switches joined in a RING, controlled by a remote ONOS controller.

Ring order (follows the building plan):
  s1(A) - s2(B) - s3(C) - s4(D) - s5(Server Room) - s7(F) - s6(E) - back to s1(A)

Start ONOS first and activate: org.onosproject.openflow, org.onosproject.fwd
(and org.onosproject.proxyarp). Then run:
    sudo python3 task2_onos_ring.py [ONOS_IP]
"""

import sys
from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel, info

ONOS_IP = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'
LINK_BW = 100     # Mbit/s on every link, so the TCP result is easy to interpret


def campus():
    net = Mininet(controller=None, switch=OVSSwitch, link=TCLink,
                  autoSetMacs=False)

    info('*** Adding remote ONOS controller at %s:6653\n' % ONOS_IP)
    c0 = net.addController('c0', controller=RemoteController,
                           ip=ONOS_IP, port=6653)

    info('*** Adding one switch per room\n')
    sw = {}
    rooms = [('s1', 'Lecture Room A'), ('s2', 'Lecture Room B'),
             ('s3', 'Lecture Room C'), ('s4', 'Lecture Room D'),
             ('s5', 'Server Room'), ('s6', 'Lecture Room E'),
             ('s7', 'Lecture Room F')]
    for name, room in rooms:
        sw[name] = net.addSwitch(name, protocols='OpenFlow13')

    info('*** Adding hosts and servers (Class B, /16)\n')
    h1 = net.addHost('h1', ip='172.16.1.1/16', mac='00:00:00:00:00:01')
    h2 = net.addHost('h2', ip='172.16.1.2/16', mac='00:00:00:00:00:02')
    h3 = net.addHost('h3', ip='172.16.1.3/16', mac='00:00:00:00:00:03')
    h4 = net.addHost('h4', ip='172.16.1.4/16', mac='00:00:00:00:00:04')
    h5 = net.addHost('h5', ip='172.16.2.5/16', mac='00:00:00:00:00:05')
    h6 = net.addHost('h6', ip='172.16.2.6/16', mac='00:00:00:00:00:06')
    srv1 = net.addHost('srv1', ip='172.16.10.1/16', mac='00:00:00:00:00:11')
    srv2 = net.addHost('srv2', ip='172.16.10.2/16', mac='00:00:00:00:00:12')

    info('*** Host-to-switch links\n')
    net.addLink(h1, sw['s1'], bw=LINK_BW)    # Lecture Room A
    net.addLink(h2, sw['s2'], bw=LINK_BW)    # Lecture Room B
    net.addLink(h3, sw['s3'], bw=LINK_BW)    # Lecture Room C
    net.addLink(h4, sw['s4'], bw=LINK_BW)    # Lecture Room D
    net.addLink(h5, sw['s6'], bw=LINK_BW)    # Lecture Room E
    net.addLink(h6, sw['s7'], bw=LINK_BW)    # Lecture Room F
    net.addLink(srv1, sw['s5'], bw=LINK_BW)  # Server Room
    net.addLink(srv2, sw['s5'], bw=LINK_BW)  # Server Room

    info('*** Ring of switches\n')
    ring = ['s1', 's2', 's3', 's4', 's5', 's7', 's6']
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        net.addLink(sw[a], sw[b], bw=LINK_BW)

    info('*** Starting network\n')
    net.start()        # builds, starts c0 and connects every switch to ONOS

    info('\n*** Useful commands:\n'
         '  pingall                      (also lets ONOS discover the hosts)\n'
         '  xterm srv1 h5\n'
         '  [srv1 xterm] iperf -s -p 1198 -i 1\n'
         '  [h5 xterm]   iperf -c 172.16.10.1 -p 1198 -t 120 -i 1\n'
         '  ONOS GUI: http://%s:8181/onos/ui  (onos / rocks)\n\n' % ONOS_IP)
    CLI(net)
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    campus()
