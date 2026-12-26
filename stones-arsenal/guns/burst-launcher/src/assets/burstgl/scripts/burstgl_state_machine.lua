-- Burst grenade launcher: the default behavior, but the drum is wider than the box, so the hand has to reach further out for it.
local default = require("tacz_default_state_machine")
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local MAIN_TRACK = default.MAIN_TRACK
local main_track_states = default.main_track_states

local idle = setmetatable({}, { __index = main_track_states.idle })

function idle.transition(this, context, input)
    if (input == INPUT_RELOAD) then
        local name = context:getAmmoCount() <= 0 and "reload_empty" or "reload_tactical"
        if (context:getAttachment("EXTENDED_MAG") == "burstgl:drum_24") then
            name = name .. "_drum"
        end
        context:runAnimation(name, context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK), false, PLAY_ONCE_STOP, 0.2)
        return this.main_track_states.idle
    end
    return main_track_states.idle.transition(this, context, input)
end

return setmetatable({
    main_track_states = setmetatable({ idle = idle }, { __index = main_track_states })
}, { __index = default })
