# Fix a subnet mask

An address such as `192.168.1.10/24` carries two pieces of information: the
machine's address and, after the slash, its mask. The mask says how far its
network goes. Before every send, the machine uses it to choose: deliver the
message itself to a neighbour, or hand it to the router. With a wrong mask, a
printer two metres away becomes "unreachable" for a single computer.

The course runs in a simulated room. The challenge is about another network:
leave it alone during the course.

Related page: [IP addressing: mask and subnets](https://www.stephane-robert.info/docs/reseaux/fondamentaux/ip-sous-reseaux/) (in French).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your workstation:

```bash
dsoxlab run l4-fix-a-subnet-mask
```

Either way, the terminal stays on your workstation.

## 📚 1. The room

The lab fits in a single virtual machine. Inside it, simulated machines each
have their own `eth0` interface:

| Machine | Role |
|---|---|
| `desk` | the desktop computer, the one with a problem |
| `laptop` | a laptop |
| `printer` | the printer |
| `router` | the router, between the room and the other room |
| `server` | a server, in the other room |

Open a session on the virtual machine:

```bash
dsoxlab ssh debian-linux-1
```

Then enter the desktop computer:

```bash
entrer desk
```

The prompt shows the machine's name: `student@desk:~$`. To change machines,
type `exit`, then `entrer laptop`. A wrong mask in a simulated machine does
not cut your session.

## 📚 2. Read address and mask

```bash
ip -br addr
```

```text
lo               UNKNOWN        127.0.0.1/8
eth0@if55        UP             192.168.1.10/25
```

The `eth0` line gives the address `192.168.1.10` and the mask `/25`. The
number after `@if` changes from one start to the next: ignore it.

**Exercise 1.** Enter the five machines one after the other and fill in this
table.

| Machine | Address | Mask |
|---|---|---|
| `desk` | 192.168.1.10 | /25 |
| `laptop` | | |
| `printer` | | |
| `router` | | |
| `server` | | |

<details>
<summary>Answer</summary>

| Machine | Address | Mask |
|---|---|---|
| `desk` | 192.168.1.10 | /25 |
| `laptop` | 192.168.1.20 | /24 |
| `printer` | 192.168.1.200 | /24 |
| `router` | 192.168.1.1 (eth0) and 192.168.2.1 (eth1) | /24 and /24 |
| `server` | 192.168.2.30 | /24 |

The router has two interfaces, one per room. Only `desk` does not have `/24`.

</details>

## 📚 3. Neighbour or not?

`ip route get` shows the decision the machine takes for an address, without
sending anything.

**Exercise 2.** Go back to `desk`. For the laptop (`192.168.1.20`), then for
the printer (`192.168.1.200`), write down your answer before you type:
directly, through the router, or neither? Then check:

```bash
ip route get 192.168.1.20
```

<details>
<summary>Answer</summary>

```text
192.168.1.20 dev eth0 src 192.168.1.10 uid 1000
    cache
```

```text
RTNETLINK answers: Network is unreachable
```

For the laptop: `dev eth0` without `via`, so directly. For the printer: the
machine does not know where to send it. With `/25`, the network of `desk`
stops at `192.168.1.127`, and `192.168.1.200` is beyond it. `desk` has no
router to hand it to:

```bash
ip route
```

```text
192.168.1.0/25 dev eth0 proto kernel scope link src 192.168.1.10
```

A single line, no `default`. `ping -c 3 192.168.1.200` answers at once
`ping: connect: Network is unreachable`: nothing left the machine.

</details>

## 📚 4. Read a network's range

`ipcalc` gives the limits of a network from an address and a mask:

```bash
ipcalc -b 192.168.1.10/25
```

```text
Address:   192.168.1.10
Netmask:   255.255.255.128 = 25
Wildcard:  0.0.0.127
=>
Network:   192.168.1.0/25
HostMin:   192.168.1.1
HostMax:   192.168.1.126
Broadcast: 192.168.1.127
Hosts/Net: 126                   Class C, Private Internet
```

`HostMin` and `HostMax` are the first and last addresses a machine can carry.
`Hosts/Net` gives how many there are. `255.255.255.128` is the same mask as
`/25`, written another way.

**Exercise 3.** Give the first and last usable addresses for `172.16.8.70/26`,
then for `10.8.6.9/22`.

<details>
<summary>Answer</summary>

| Network | HostMin | HostMax | Hosts/Net |
|---|---|---|---|
| `172.16.8.70/26` | 172.16.8.65 | 172.16.8.126 | 62 |
| `10.8.6.9/22` | 10.8.4.1 | 10.8.7.254 | 1022 |

With `/22`, the third number changes inside the same network: from 4 to 7.
Two addresses can be neighbours without starting with the same three numbers.

</details>

## 📚 5. Replace a mask

The mask is part of the address: you do not change it, you add the address
with the right mask, then remove the old one. In `desk`:

```bash
sudo ip addr add 192.168.1.10/24 dev eth0
ip -br addr
```

```text
eth0@if55        UP             192.168.1.10/25 192.168.1.10/24
```

Both live together for a while, without any message.

**Exercise 4.** Write the command that removes the old address yourself.
Check that only one is left, then that the printer answers.

<details>
<summary>Answer</summary>

```bash
sudo ip addr del 192.168.1.10/25 dev eth0
ip -br addr
ping -c 3 192.168.1.200
```

```text
eth0@if55        UP             192.168.1.10/24
```

```text
3 packets transmitted, 3 received, 0% packet loss, time 2055ms
```

</details>

## 📚 6. A mask too narrow, with a router

Now give `desk` its router, and check that it leads to the other room:

```bash
sudo ip route add default via 192.168.1.1
ping -c 3 192.168.2.30
```

The server answers.

**Exercise 5.** Put the `/25` mask back on `desk`, with the two commands of
exercise 4 in this order: the new one first, the old one next. Then run
`ip route get` and `ping` towards the printer again. Compare with exercise 2.

<details>
<summary>Answer</summary>

```bash
sudo ip addr add 192.168.1.10/25 dev eth0
sudo ip addr del 192.168.1.10/24 dev eth0
ip route get 192.168.1.200
ping -c 3 192.168.1.200
```

```text
192.168.1.200 via 192.168.1.1 dev eth0 src 192.168.1.10 uid 1000
    cache
```

```text
3 packets transmitted, 0 received, 100% packet loss, time 2056ms
```

The cause is the same: with `/25`, the printer is not a neighbour. But this
time `desk` has a router, so it hands the message over (`via 192.168.1.1`).
That router sends nothing back into the room the message came from. The
result: no error message any more, just silence, and `ping` waits about ten
seconds before giving up.

</details>

## 📚 7. A mask too wide

Put `/24` back on `desk`, as in exercise 4.

**Exercise 6.** Replace `/24` with `/16`. Before typing anything else,
predict: which machine stops answering? Test it, then check that the printer
still answers.

<details>
<summary>Answer</summary>

```bash
sudo ip addr add 192.168.1.10/16 dev eth0
sudo ip addr del 192.168.1.10/24 dev eth0
ip route get 192.168.2.30
ping -c 3 192.168.2.30
```

```text
192.168.2.30 dev eth0 src 192.168.1.10 uid 1000
    cache
```

```text
From 192.168.1.10 icmp_seq=1 Destination Host Unreachable
From 192.168.1.10 icmp_seq=2 Destination Host Unreachable
From 192.168.1.10 icmp_seq=3 Destination Host Unreachable
```

It is the server in the other room. With `/16`, `desk` believes everything
starting with `192.168.` is in its room. It looks for the server around itself
instead of going through the router (no more `via`), and nobody answers. The
default route is still there, but it is no longer used for that address. The
printer still answers: it really is in the room.

</details>

The order of the two commands matters. If you first remove the only address
of `desk`, its default route goes away with it, and you have to add it again.

## 📚 8. Put the room back

In `desk`, put `/25` back and remove the router:

```bash
sudo ip addr add 192.168.1.10/25 dev eth0
sudo ip addr del 192.168.1.10/16 dev eth0
sudo ip route del default
```

Type `exit` twice: once to leave `desk`, once to leave the virtual machine.

Version in this lab: `ipcalc` 0.51 on Debian 13. On AlmaLinux and Fedora, the
program named `ipcalc` is another tool, with other options and another output.

## 🎯 The challenge

You can now read a mask, predict a route, read a range and replace a mask.
Open the mission:

```bash
dsoxlab challenge l4-fix-a-subnet-mask
```

## Troubleshooting

| Symptom | Likely cause | Check |
|---|---|---|
| `entrer: command not found` | you are on your workstation, not on the virtual machine | `dsoxlab ssh debian-linux-1` |
| `entrer desk` answers with the list of machines | the name is mistyped, or the lab was cleaned | `dsoxlab run l4-fix-a-subnet-mask` |
| `Error: ipv4: Address already assigned.` after `ip addr add` | this address, with this mask, is already there | `ip -br addr` |
| `RTNETLINK answers: Operation not permitted` | `sudo` is missing before `ip addr` or `ip route add` | run it again with `sudo` |
| `ping` only returns after about ten seconds | no answer comes back: this is the silence of exercise 5 | `ip route get <address>` |
