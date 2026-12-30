"""Illustrative paths through a fictional research cloud.

These are conceptual milestones, not a protocol trace. Each step includes a
short engineering question to connect the diagram to troubleshooting practice.
"""

PATHS = [
    {
        "id": "launch",
        "label": "Launch a VM",
        "description": "A researcher requests a Linux virtual machine for a new analysis.",
        "steps": [
            ("user", "Researcher", "Choose a size and image",
             "The researcher chooses an operating system image, a network and a flavor. "
             "The flavor specifies the virtual CPU and memory request.",
             "Does the project have enough quota for another instance?"),
            ("api", "Nova API", "Accept the request",
             "The OpenStack Compute API checks the request and records the new instance. "
             "Acceptance starts the build process. The guest is still waiting to boot.",
             "Was the request rejected, or is the instance waiting for a host?"),
            ("route", "Scheduler", "Find a suitable host",
             "Nova uses resource information from Placement to identify candidate hosts. "
             "The scheduler applies constraints and ranks the eligible hosts.",
             "Can one eligible host satisfy the whole request, even if the cluster has spare capacity?"),
            ("server", "Linux host", "Start the guest",
             "On the chosen host, Nova coordinates the required resources. In this example "
             "libvirt manages a QEMU virtual machine accelerated by KVM.",
             "Did the guest boot, and does its console show a working operating system?"),
        ],
    },
    {
        "id": "read",
        "label": "Read a dataset",
        "description": "An analysis worker reads an uncached block from a Ceph-backed volume.",
        "steps": [
            ("server", "Guest VM", "Request a block",
             "The analysis process opens a file on its attached volume. A read that misses "
             "the guest cache reaches the virtual disk.",
             "Are workers waiting on reads or already busy processing earlier data?"),
            ("chip", "QEMU", "Translate the read",
             "QEMU uses the Ceph block device library, librbd, to translate the guest’s "
             "block request into operations on objects in the storage pool.",
             "Does the host have CPU time available to process the guest’s I/O?"),
            ("network", "Network", "Reach the storage nodes",
             "The Ceph client uses its cluster map to find the storage daemons responsible "
             "for the objects. Read traffic crosses the network without going through the Nova scheduler.",
             "Does throughput plateau when several workers share the same link?"),
            ("disk", "Ceph OSDs", "Return the data",
             "An object storage daemon (OSD) serves the requested object data. The bytes "
             "travel back to the guest, where the worker can continue its analysis.",
             "Do slow reads affect one volume or many workloads sharing the storage pool?"),
        ],
    },
]
