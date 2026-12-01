"""Boot servers from a volume without sending the image twice.

When ``boot_from_volume`` is enabled in task_arguments.yaml, task.yaml adds a
``block_device_mapping_v2`` entry to every scenario that spawns servers. The
scenarios still require their regular ``image`` argument though, and
novaclient then prepends a local disk boot entry for that image
(``destination_type: local``). Nova treats the request as a local disk boot
and e.g. rejects it for flavors with a zero disk ("Only volume-backed servers
are allowed for flavors with zero disk").

This plugin wraps ``NovaScenario._boot_server``, which all those scenarios use
to create their servers. If the server boots from a volume created from an
image (a mapping entry with ``boot_index: 0``, ``source_type: image`` and
``destination_type: volume``), it

- fills in the ``uuid`` of that entry with the image the scenario resolved
  from ``image_name``, unless image_id was set explicitly, and
- boots the server without the image argument, so the volume is the only
  boot source.

Servers without such a mapping entry are booted exactly as before.

Tied to rally-openstack 4.1.0 (NovaScenario._boot_server). Check this file
when upgrading rally-openstack.
"""

import copy
import functools

from rally.common import logging

from rally_openstack.task.scenarios.nova import utils as nova_utils

LOG = logging.getLogger(__name__)

_MARKER = "_boot_from_volume_patched"


def _volume_boot_entry(bdms):
    for bdm in bdms or []:
        if (str(bdm.get("boot_index")) == "0"
                and bdm.get("source_type") == "image"
                and bdm.get("destination_type") == "volume"):
            return bdm
    return None


def _image_id(image):
    # The scenarios pass an image ID (string) or an image object
    return getattr(image, "id", image)


def _wrap(boot_server):

    @functools.wraps(boot_server)
    def _boot_server(self, image, flavor, auto_assign_nic=False, **kwargs):
        boot_entry = _volume_boot_entry(kwargs.get("block_device_mapping_v2"))
        if boot_entry is None:
            return boot_server(self, image, flavor,
                               auto_assign_nic=auto_assign_nic, **kwargs)

        # Copy, so the scenario args are not modified between iterations
        kwargs["block_device_mapping_v2"] = copy.deepcopy(
            kwargs["block_device_mapping_v2"])
        boot_entry = _volume_boot_entry(kwargs["block_device_mapping_v2"])
        if not boot_entry.get("uuid"):
            if not image:
                raise ValueError("boot from volume: no image given to create "
                                 "the boot volume from")
            boot_entry["uuid"] = _image_id(image)
        LOG.debug("Booting server from a volume created from image %s"
                  % boot_entry["uuid"])
        return boot_server(self, None, flavor,
                           auto_assign_nic=auto_assign_nic, **kwargs)

    setattr(_boot_server, _MARKER, True)
    return _boot_server


# Rally may import plugin files more than once (e.g. when Python starts the
# worker processes via "forkserver"). Only wrap the original method once.
if not getattr(nova_utils.NovaScenario._boot_server, _MARKER, False):
    nova_utils.NovaScenario._boot_server = _wrap(
        nova_utils.NovaScenario._boot_server)
