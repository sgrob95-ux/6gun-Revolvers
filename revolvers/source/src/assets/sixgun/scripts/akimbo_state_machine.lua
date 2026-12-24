-- Two revolvers in one slot: shots alternate right, left, right... In AUTO the quick shot animation is used.
local default = require("tacz_default_state_machine")
local GUN_KICK_TRACK_LINE = default.GUN_KICK_TRACK_LINE
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local MUZZLE_TRACK = default.PARALLEL_TRACK_1

local gun_kick_state = { next_side = "r" }

function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        local side = gun_kick_state.next_side
        gun_kick_state.next_side = (side == "r") and "l" or "r"
        -- flash and bullet trail start at one muzzle marker: hold it on this gun, then ready it on the next one
        context:runAnimation("side_" .. side, context:getTrack(STATIC_TRACK_LINE, MUZZLE_TRACK), false, PLAY_ONCE_HOLD, 0)
        local name = (context:getFireMode() == AUTO) and "shoot_fast_" or "shoot_"
        context:runAnimation(name .. side, context:findIdleTrack(GUN_KICK_TRACK_LINE, false), true, PLAY_ONCE_STOP, 0)
    end
    return nil
end

local M = setmetatable({
    gun_kick_state = gun_kick_state
}, {__index = default})

function M:initialize(context)
    default.initialize(self, context)
    gun_kick_state.next_side = "r"
end

return M
