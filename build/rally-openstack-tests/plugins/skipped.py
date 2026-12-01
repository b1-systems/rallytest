"""Placeholder scenarios for workloads that are skipped on purpose.

When ``boot_from_volume`` is enabled in task_arguments.yaml, some upstream
scenarios cannot boot their servers from a volume. Instead of silently
dropping them, task.yaml replaces each of them with the matching placeholder
below. The placeholder does nothing except record the reason, so the
workload still shows up in the HTML report (name, description and the
"Scenario Data" tab) together with an explanation why it was skipped.

Rally has no "skipped" state, so these placeholders always succeed.
"""

from rally import exceptions
from rally.task import scenario


class _Skipped(scenario.Scenario):

    def run(self, reason=""):
        """Do nothing and record why the original scenario was skipped.

        :param reason: human readable explanation shown in the report
        """
        self.add_output(complete={
            "title": "Skipped",
            "description": "This workload was skipped on purpose",
            "chart_plugin": "TextArea",
            "data": [reason or "No reason given."],
        })


_SKIPPED_SCENARIOS = [
    "SkippedNeutronTrunks.boot_server_with_subports",
    "SkippedNeutronTrunks.boot_server_and_add_subports",
    "SkippedNeutronTrunks.boot_server_and_batch_add_subports",
    "SkippedNovaServers.snapshot_server",
    "SkippedNovaServers.boot_and_rebuild_server",
    "SkippedNovaServers.boot_and_bounce_server",
]

# Every placeholder needs its own class, because Rally registers plugins
# per class. The class name is derived from the scenario name.
#
# Rally loads plugin files without registering them as a regular module. If
# Python starts the worker processes via "forkserver" (default since 3.14),
# the class gets pickled, which imports this file a second time. Reuse the
# already registered classes then instead of registering them twice.
for _name in _SKIPPED_SCENARIOS:
    _cls_name = "".join(p[:1].upper() + p[1:]
                        for p in _name.replace(".", "_").split("_"))
    try:
        _cls = scenario.Scenario.get(_name, allow_hidden=True)
    except exceptions.PluginNotFound:
        _cls = scenario.configure(name=_name)(
            type(_cls_name, (_Skipped,), {"__doc__": _Skipped.run.__doc__}))
    globals()[_cls_name] = _cls
