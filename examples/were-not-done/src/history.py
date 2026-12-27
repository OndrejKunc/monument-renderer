"""One city endures, one is reunited. No impact on identifiable people is shown."""

from edit import Shot
from westminster import london
from abbey_paul import stpaul
from abbey_lights import minute_camera as timepiece, raid_camera as defiance

cut_e = (
    [
        Shot(38.035, "clock", london, timepiece, 12),
        Shot(39.445, "blackout", london, defiance, 10),
        Shot(40.706, "london", london, defiance, 10),
        Shot(41.865, "cathedral", stpaul, defiance, 11),
    ],
    44.08,
)
