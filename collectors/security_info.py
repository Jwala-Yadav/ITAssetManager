from core.models import NOT_AVAILABLE
from core.utils import as_list, ps_json


def collect(logger):
    defender = ps_json("Get-MpComputerStatus | Select-Object AntivirusEnabled,RealTimeProtectionEnabled,AntivirusSignatureAge,AntispywareEnabled,AntispywareSignatureAge", logger, {})
    firewall = as_list(ps_json("Get-NetFirewallProfile | Select-Object Name,Enabled", logger, []))
    return {"defender": defender or {}, "firewall": firewall}
