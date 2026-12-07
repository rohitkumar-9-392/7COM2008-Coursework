#!/usr/bin/env python3
"""
7COM2008 Wireless Mobile and Cloud Networking - TASK 3
Student ID: 25075044

Cloud access emulation: H1 and H2 -> s1 -> s2 -> s3 -> NAT -> Internet,
where the static website is hosted on render.com.

The NAT node (nat0) sits in the root namespace, attaches to s3 and
masquerades the 10.0.0.0/24 hosts out of the VM's real internet interface.

Run:   sudo python3 task3_cloud.py
Then:  xterm h1     ->   lynx https://<your-site>.onrender.com
"""

import os
import shutil
from mininet.net import Mininet
from mininet.node import DefaultController
from mininet.cli import CLI
from mininet.log import setLogLevel, info

RESOLV = '/etc/resolv.conf'
BACKUP = '/tmp/resolv.conf.mn-backup'


def fix_dns():
    """Mininet hosts share the VM's /etc/resolv.conf. On Ubuntu it points to
    127.0.0.53 (systemd-resolved), which is not reachable from inside a host
    namespace, so web names would not resolve in H1. Point it at a public
    resolver for the duration of the emulation; restored on exit."""
    try:
        with open(RESOLV) as f:
            content = f.read()
    except OSError:
        return False
    if '127.0.0.53' in content:
        shutil.copy(RESOLV, BACKUP)
        os.remove(RESOLV)                 # may be a symlink to systemd's file
        with open(RESOLV, 'w') as f:
            f.write('nameserver 8.8.8.8\nnameserver 1.1.1.1\n')
        info('*** DNS for hosts set to 8.8.8.8 (backup in %s)\n' % BACKUP)
        return True
    return False


def restore_dns(changed):
    if changed and os.path.exists(BACKUP):
        os.remove(RESOLV)
        shutil.copy(BACKUP, RESOLV)
        info('*** /etc/resolv.conf restored\n')


def cloud():
    net = Mininet(controller=DefaultController, ipBase='10.0.0.0/24')

    info('*** Controller\n')
    net.addController('c0')

    info('*** Three switches\n')
    s1 = net.addSwitch('s1')
    s2 = net.addSwitch('s2')
    s3 = net.addSwitch('s3')

    info('*** Two hosts\n')
    h1 = net.addHost('h1', ip='10.0.0.1/24', mac='00:00:00:00:00:01')
    h2 = net.addHost('h2', ip='10.0.0.2/24', mac='00:00:00:00:00:02')

    info('*** Links (Figure 3)\n')
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(s1, s2)
    net.addLink(s2, s3)

    info('*** NAT gateway on s3 towards the internet (render.com)\n')
    # addNAT links nat0 (root namespace) to s3 with address 10.0.0.254.
    # When the network starts, nat0 turns on IP forwarding and adds an
    # iptables MASQUERADE rule out of the VM's real internet interface.
    net.addNAT(name='nat0', connect=s3, ip='10.0.0.254/24')

    dns_changed = fix_dns()
    try:
        net.start()
        # Point both hosts at the NAT gateway (same as typing
        # 'h1 ip route add default via 10.0.0.254' in the CLI).
        for h in (h1, h2):
            h.cmd('ip route replace default via 10.0.0.254')
        info('*** h1 routes:\n' + h1.cmd('ip route'))
        info('\n*** Useful commands:\n'
             '  h1 ip route                 (default via 10.0.0.254)\n'
             '  h1 ping -c 3 8.8.8.8        (internet by IP)\n'
             '  h1 ping -c 3 onrender.com   (internet by name)\n'
             '  xterm h1\n'
             '  [h1 xterm] lynx https://<your-site>.onrender.com\n'
             '  [h1 xterm] curl -I https://<your-site>.onrender.com\n\n')
        CLI(net)
    finally:
        net.stop()
        restore_dns(dns_changed)


if __name__ == '__main__':
    setLogLevel('info')
    cloud()
