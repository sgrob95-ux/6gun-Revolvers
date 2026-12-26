-- M150: one round. The fired case stays in the chamber until the bolt is opened, so it only flies out during the reload.
-- With the sideways magazine (8 rounds) the bolt is worked after every shot that leaves a round in it.
-- The mod sends m150_bipod_down / m150_bipod_up every tick; the bipod pose sits above the idle pose.
local default = require("tacz_default_state_machine")
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local GUN_KICK_TRACK_LINE = default.GUN_KICK_TRACK_LINE
local BIPOD_TRACK = default.SAFETY_TRACK
local MAIN_TRACK = default.MAIN_TRACK
local main_track_states = default.main_track_states

local idle = setmetatable({}, { __index = main_track_states.idle })
local gun_kick_state = { shot = "shoot" }
local case = { spent = false, eject_at = -1, cycle_at = -1 }

local function has_magazine(context) return context:getAttachment("EXTENDED_MAG") == "m150:mag_8" end
local function after(context, seconds) return context:getCurrentTimestamp() + seconds * 1000 end
local bipod = { up = {}, down = {} }

function bipod.up.entry(this, context) gun_kick_state.shot = "shoot" end
function bipod.down.entry(this, context) gun_kick_state.shot = "shoot_bipod" end

function bipod.up.transition(this, context, input)
    if (input == "m150_bipod_down") then
        context:runAnimation("static_bipod", context:getTrack(STATIC_TRACK_LINE, BIPOD_TRACK), false, LOOP, 0.35)
        return bipod.down
    end
end

function bipod.down.transition(this, context, input)
    if (input == "m150_bipod_up") then
        context:runAnimation("static_idle", context:getTrack(STATIC_TRACK_LINE, BIPOD_TRACK), false, LOOP, 0.3)
        return bipod.up
    end
end

function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        case.spent = true
        -- the count still includes the round being fired
        if (has_magazine(context) and context:getAmmoCount() > 1) then
            case.cycle_at = after(context, context:getStateMachineParams().cycle_delay)
        end
        context:runAnimation(gun_kick_state.shot, context:findIdleTrack(GUN_KICK_TRACK_LINE, false), true, PLAY_ONCE_STOP, 0)
    end
    return nil
end

function idle.update(this, context)
    if (case.cycle_at >= 0 and context:getCurrentTimestamp() >= case.cycle_at) then
        context:runAnimation(context:getAimingProgress() > 0.5 and "cycle_aim" or "cycle", context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK), false, PLAY_ONCE_STOP, 0.08)
        case.cycle_at = -1
        case.spent = false
        case.eject_at = after(context, context:getStateMachineParams().cycle_shell_ejecting_time)
    end
    if (case.eject_at >= 0 and context:getCurrentTimestamp() >= case.eject_at) then
        context:popShellFrom(0)
        case.eject_at = -1
    end
end

function idle.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        return nil
    end
    if (input == INPUT_RELOAD) then
        local name, eject = "reload_dry", context:getStateMachineParams().reload_shell_ejecting_time
        if (has_magazine(context)) then
            name = context:getAmmoCount() > 0 and "reload_mag_tactical" or "reload_mag_empty"
            eject = context:getStateMachineParams().mag_shell_ejecting_time
        elseif (case.spent) then
            name = "reload_empty"
        end
        context:runAnimation(name, context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK), false, PLAY_ONCE_STOP, 0.1)
        if (case.spent) then
            case.eject_at = after(context, eject)
        end
        case.cycle_at = -1
        case.spent = false
        return this.main_track_states.idle
    end
    return main_track_states.idle.transition(this, context, input)
end

local M = setmetatable({
    gun_kick_state = gun_kick_state,
    main_track_states = setmetatable({ idle = idle }, { __index = main_track_states })
}, { __index = default })

function M:initialize(context)
    default.initialize(self, context)
    gun_kick_state.shot = "shoot"
    case.spent = false
    case.eject_at = -1
    case.cycle_at = -1
end

function M:states()
    local states = default.states(self)
    states[#states + 1] = bipod.up
    return states
end

return M
