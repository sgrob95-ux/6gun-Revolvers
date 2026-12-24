-- Two M250s in one slot: shots alternate right, left, right...
local default = require("tacz_default_state_machine")
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local GUN_KICK_TRACK_LINE = default.GUN_KICK_TRACK_LINE
local MUZZLE_TRACK = default.PARALLEL_TRACK_1

local gun_kick_state = { next_side = "r" }

function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        local side = gun_kick_state.next_side
        gun_kick_state.next_side = (side == "r") and "l" or "r"
        -- flash and bullet trail start at one muzzle marker: hold it on this gun, then ready it on the next one
        context:runAnimation("side_" .. side, context:getTrack(STATIC_TRACK_LINE, MUZZLE_TRACK), false, PLAY_ONCE_HOLD, 0)
        context:runAnimation("shoot_calm_" .. side, context:findIdleTrack(GUN_KICK_TRACK_LINE, false), true, PLAY_ONCE_STOP, 0)
    end
    return nil
end

-- empties leave from the gun that fired (this runs before gun_kick_state picks the next side)
local idle = setmetatable({}, { __index = default.main_track_states.idle })

function idle.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        context:popShellFrom((gun_kick_state.next_side == "r") and 0 or 1)
        return this.main_track_states.idle
    end
    return default.main_track_states.idle.transition(this, context, input)
end

local M = setmetatable({
    gun_kick_state = gun_kick_state,
    main_track_states = setmetatable({ idle = idle }, { __index = default.main_track_states })
}, { __index = default })

function M:initialize(context)
    default.initialize(self, context)
    gun_kick_state.next_side = "r"
end

return M
