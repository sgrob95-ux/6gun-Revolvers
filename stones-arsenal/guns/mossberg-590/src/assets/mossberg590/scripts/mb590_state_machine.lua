-- Mossberg 590: a quick rack from the hip, a steadier one while aiming, shell-by-shell reload.
-- A blank never arrives as INPUT_SHOOT. The mod sends INPUT_CLICK instead: the trigger moves and nothing else happens.
local default = require("tacz_manual_action_state_machine")
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local MAIN_TRACK = default.MAIN_TRACK
local main_track_states = default.main_track_states

local INPUT_CLICK = "mb590_click"

local function mainTrack(context)
    return context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK)
end

local idle_state = setmetatable({}, {__index = main_track_states.idle})
local gun_kick_state = setmetatable({}, {__index = default.gun_kick_state})
local reload_state = { need = 0, loaded = 0, stopping = false, spent = false, eject_at = -1 }

-- a fired shell stays in the chamber until the action is worked: by the bolt, or by the reload if it was the last one
function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        reload_state.spent = true
    elseif (input == INPUT_CLICK) then
        reload_state.spent = true
        context:runAnimation("click", context:findIdleTrack(default.GUN_KICK_TRACK_LINE, false), true, PLAY_ONCE_STOP, 0)
        return nil
    end
    return default.gun_kick_state.transition(this, context, input)
end

function idle_state.transition(this, context, input)
    if (input == INPUT_BOLT) then
        reload_state.spent = false
        local name = (context:getAimingProgress() > 0.5) and "bolt_aim" or "bolt"
        context:runAnimation(name, mainTrack(context), false, PLAY_ONCE_STOP, 0.04)
        return this.main_track_states.bolt
    end
    if (input == INPUT_RELOAD) then
        return this.main_track_states.reload
    end
    if (input == INPUT_INSPECT and context:getAimingProgress() < 1) then
        -- a shell in the chamber, fired or not, is only peeked at
        local name = (context:hasBulletInBarrel() or reload_state.spent) and "inspect" or "inspect_empty"
        context:runAnimation(name, mainTrack(context), false, PLAY_ONCE_STOP, 0.1)
        return this.main_track_states.inspect
    end
    return main_track_states.idle.transition(this, context, input)
end

function reload_state.entry(this, context)
    reload_state.need = context:getMaxAmmoCount() - context:getAmmoCount()
    reload_state.loaded = 0
    reload_state.stopping = false
    reload_state.eject_at = -1
    local intro = "reload_intro"
    if (not context:hasBulletInBarrel()) then
        intro = "reload_intro_empty"
        if (reload_state.spent) then
            reload_state.eject_at = context:getCurrentTimestamp() + context:getStateMachineParams().intro_shell_ejecting_time * 1000
        end
    end
    reload_state.spent = false
    context:runAnimation(intro, mainTrack(context), false, PLAY_ONCE_HOLD, 0.05)
end

-- One loop per shell. A cancelled reload finishes the step it is in, the gun script does the same.
function reload_state.update(this, context)
    if (reload_state.eject_at >= 0 and context:getCurrentTimestamp() >= reload_state.eject_at) then
        context:popShellFrom(0)
        reload_state.eject_at = -1
    end
    local track = mainTrack(context)
    if (not context:isHolding(track)) then
        return
    end
    if (reload_state.stopping or reload_state.loaded >= reload_state.need or not context:hasAmmoToConsume()) then
        context:trigger(this.INPUT_RELOAD_RETREAT)
    else
        context:runAnimation("reload_loop", track, false, PLAY_ONCE_HOLD, 0)
        reload_state.loaded = reload_state.loaded + 1
    end
end

function reload_state.transition(this, context, input)
    if (input == INPUT_CANCEL_RELOAD) then
        reload_state.stopping = true
        return nil
    end
    if (input == this.INPUT_RELOAD_RETREAT) then
        context:runAnimation("reload_end", mainTrack(context), false, PLAY_ONCE_STOP, 0)
        return this.main_track_states.idle
    end
    if (input == INPUT_PUT_AWAY) then
        return main_track_states.idle.transition(this, context, input)
    end
    return nil
end

local M = setmetatable({
    main_track_states = setmetatable({
        idle = idle_state,
        reload = reload_state
    }, {__index = main_track_states}),
    gun_kick_state = gun_kick_state,
    INPUT_RELOAD_RETREAT = "mb590_reload_retreat"
}, {__index = default})

function M:initialize(context)
    default.initialize(self, context)
    reload_state.need = 0
    reload_state.loaded = 0
    reload_state.stopping = false
    reload_state.spent = false
    reload_state.eject_at = -1
end

return M
