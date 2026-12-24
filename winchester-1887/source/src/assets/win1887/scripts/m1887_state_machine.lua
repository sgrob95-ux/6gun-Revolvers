-- Winchester 1887: spin-cock after a hip shot, plain lever stroke while aiming, shells fed one at a time.
local default = require("tacz_manual_action_state_machine")
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local MAIN_TRACK = default.MAIN_TRACK
local main_track_states = default.main_track_states

local function mainTrack(context)
    return context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK)
end

local idle_state = setmetatable({}, {__index = main_track_states.idle})
local reload_state = { need = 0, loaded = 0, stopping = false }

function idle_state.transition(this, context, input)
    if (input == INPUT_BOLT) then
        local name = (context:getAimingProgress() > 0.5) and "bolt_aim" or "bolt"
        context:runAnimation(name, mainTrack(context), false, PLAY_ONCE_STOP, 0.04)
        return this.main_track_states.bolt
    end
    if (input == INPUT_RELOAD) then
        return this.main_track_states.reload
    end
    if (input == INPUT_INSPECT and context:getAimingProgress() < 1) then
        -- the trick needs a live shell in the chamber
        local name = context:hasBulletInBarrel() and "inspect" or "inspect_empty"
        context:runAnimation(name, mainTrack(context), false, PLAY_ONCE_STOP, 0.1)
        return this.main_track_states.inspect
    end
    return main_track_states.idle.transition(this, context, input)
end

function reload_state.entry(this, context)
    reload_state.need = context:getMaxAmmoCount() - context:getAmmoCount()
    if (not context:hasBulletInBarrel()) then
        reload_state.need = reload_state.need + 1
    end
    reload_state.loaded = 0
    reload_state.stopping = false
    context:runAnimation("reload_intro", mainTrack(context), false, PLAY_ONCE_HOLD, 0.05)
end

-- One loop per shell. A cancelled reload finishes the spin it is in, the gun script does the same.
function reload_state.update(this, context)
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
    INPUT_RELOAD_RETREAT = "m1887_reload_retreat"
}, {__index = default})

function M:initialize(context)
    default.initialize(self, context)
    reload_state.need = 0
    reload_state.loaded = 0
    reload_state.stopping = false
end

return M
