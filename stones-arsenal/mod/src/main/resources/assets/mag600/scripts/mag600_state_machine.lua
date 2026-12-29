-- TaCZ's own state machine, except that the hammer stays down on an empty gun and that a reload throws out the live rounds that are left
local default = require("tacz_default_state_machine")
local MAIN = default.main_track_states
local start = setmetatable({}, {__index = MAIN.start})
local idle = setmetatable({}, {__index = MAIN.idle})
local inspect = setmetatable({}, {__index = MAIN.inspect})
local main_track_states = setmetatable({start = start, idle = idle, inspect = inspect}, {__index = MAIN})
local gun_kick_state = setmetatable({}, {__index = default.gun_kick_state})

local function main_track(context)
    return context:getTrack(default.STATIC_TRACK_LINE, default.MAIN_TRACK)
end

function start.transition(this, context, input)
    if (input == INPUT_DRAW) then
        this.main_track_states.final.isfinal = -1
        context:runAnimation(context:getAmmoCount() > 0 and "draw" or "draw_empty", main_track(context), false, PLAY_ONCE_STOP, 0)
        return this.main_track_states.idle
    end
end

function idle.transition(this, context, input)
    if (input == INPUT_RELOAD) then
        local left = context:getAmmoCount()
        context:runAnimation(left > 0 and ("reload_tactical_" .. math.min(left, 4)) or "reload_empty", main_track(context), false, PLAY_ONCE_STOP, 0.15)
        return this.main_track_states.idle
    end
    return MAIN.idle.transition(this, context, input)
end

function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        local track = context:findIdleTrack(default.GUN_KICK_TRACK_LINE, false)
        -- the round that is being fired is still counted here
        context:runAnimation(context:getAmmoCount() > 1 and "shoot" or "shoot_last", track, true, PLAY_ONCE_STOP, 0)
    end
    return nil
end

local M = setmetatable({main_track_states = main_track_states, gun_kick_state = gun_kick_state}, {__index = default})

return M
