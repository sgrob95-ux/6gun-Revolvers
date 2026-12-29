-- Two .600 Magnums in one slot: shots go right, left, right... and a reload shakes the live rounds that are left out of the gun that still has them
local default = require("tacz_default_state_machine")
local MAIN = default.main_track_states
local start = setmetatable({}, {__index = MAIN.start})
local idle = setmetatable({}, {__index = MAIN.idle})
local main_track_states = setmetatable({start = start, idle = idle}, {__index = MAIN})
local gun_kick_state = setmetatable({ next_side = "r" }, {__index = default.gun_kick_state})

local function run(context, name, track, blend)
    context:runAnimation(name, context:getTrack(default.STATIC_TRACK_LINE, track), false, PLAY_ONCE_STOP, blend)
end

-- flash and bullet trail start at one muzzle marker: hold it on the gun that fires, then ready it on the next one
local function marker(context, name)
    context:runAnimation(name, context:getTrack(default.STATIC_TRACK_LINE, default.PARALLEL_TRACK_1), false, PLAY_ONCE_HOLD, 0)
end

function start.transition(this, context, input)
    if (input == INPUT_DRAW) then
        this.main_track_states.final.isfinal = -1
        run(context, "draw", default.MAIN_TRACK, 0)
        return this.main_track_states.idle
    end
end

function idle.transition(this, context, input)
    if (input == INPUT_RELOAD) then
        local left = context:getAmmoCount()
        run(context, left > 0 and ("reload_tactical_" .. math.min(left, 9)) or "reload_empty", default.MAIN_TRACK, 0.12)
        gun_kick_state.next_side = "r"
        marker(context, "ready")
        return this.main_track_states.idle
    end
    return MAIN.idle.transition(this, context, input)
end

function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        local side = gun_kick_state.next_side
        gun_kick_state.next_side = (side == "r") and "l" or "r"
        marker(context, "side_" .. side)
        context:runAnimation("shoot_" .. side, context:findIdleTrack(default.GUN_KICK_TRACK_LINE, false), true, PLAY_ONCE_STOP, 0)
    end
    return nil
end

local M = setmetatable({main_track_states = main_track_states, gun_kick_state = gun_kick_state}, {__index = default})

function M:initialize(context)
    default.initialize(self, context)
    gun_kick_state.next_side = "r"
end

return M
