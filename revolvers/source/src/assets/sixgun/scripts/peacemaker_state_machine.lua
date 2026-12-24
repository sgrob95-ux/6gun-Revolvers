-- Colt Single Action Army: thumb-cocked single shots, fanned hammer in AUTO, one-at-a-time reload.
local default = require("tacz_default_state_machine")
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local GUN_KICK_TRACK_LINE = default.GUN_KICK_TRACK_LINE
local BASE_TRACK = default.BASE_TRACK
local MAIN_TRACK = default.MAIN_TRACK
local main_track_states = default.main_track_states

local function isFanning(context)
    return context:getFireMode() == AUTO
end

-- Use the variant that hands the off hand back to the hammer when fanning.
local function withMode(name, context)
    if (isFanning(context)) then
        return name .. "_fan"
    end
    return name
end

-- Base pose: two-handed grip in SEMI, off hand over the hammer in AUTO.
local base_track_state = { fanning = false }

function base_track_state.entry(this, context)
    base_track_state.fanning = isFanning(context)
    local name = base_track_state.fanning and "static_fan" or "static_idle"
    context:runAnimation(name, context:getTrack(STATIC_TRACK_LINE, BASE_TRACK), false, LOOP, 0)
end

function base_track_state.update(this, context)
    local fanning = isFanning(context)
    if (fanning ~= base_track_state.fanning) then
        base_track_state.fanning = fanning
        local name = fanning and "static_fan" or "static_idle"
        context:runAnimation(name, context:getTrack(STATIC_TRACK_LINE, BASE_TRACK), false, LOOP, 0.2)
    end
end

-- Every shot gets its own blended track, so fanned recoil stacks up.
local gun_kick_state = {}

function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        local track = context:findIdleTrack(GUN_KICK_TRACK_LINE, false)
        context:runAnimation(withMode("shoot", context), track, true, PLAY_ONCE_STOP, 0)
    end
    return nil
end

local idle_state = setmetatable({}, {__index = main_track_states.idle})
local reload_state = { need = 0, loaded = 0 }

function idle_state.transition(this, context, input)
    if (input == INPUT_RELOAD) then
        return this.main_track_states.reload
    end
    if (input == INPUT_SHOOT) then
        return this.main_track_states.idle
    end
    if (input == INPUT_INSPECT and context:getAimingProgress() < 1) then
        context:runAnimation(withMode("inspect", context), context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK), false, PLAY_ONCE_STOP, 0.2)
        return this.main_track_states.inspect
    end
    return main_track_states.idle.transition(this, context, input)
end

function reload_state.entry(this, context)
    reload_state.need = context:getMaxAmmoCount() - context:getAmmoCount()
    reload_state.loaded = 0
    context:runAnimation("reload_intro", context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK), false, PLAY_ONCE_HOLD, 0.1)
end

function reload_state.update(this, context)
    local track = context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK)
    if (not context:isHolding(track)) then
        return
    end
    if (reload_state.loaded >= reload_state.need or not context:hasAmmoToConsume()) then
        context:trigger(this.INPUT_RELOAD_RETREAT)
    else
        context:runAnimation("reload_loop", track, false, PLAY_ONCE_HOLD, 0)
        reload_state.loaded = reload_state.loaded + 1
    end
end

function reload_state.transition(this, context, input)
    if (input == this.INPUT_RELOAD_RETREAT or input == INPUT_CANCEL_RELOAD) then
        context:runAnimation(withMode("reload_end", context), context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK), false, PLAY_ONCE_STOP, 0.1)
        return this.main_track_states.idle
    end
    if (input == INPUT_PUT_AWAY) then
        return main_track_states.idle.transition(this, context, input)
    end
    return nil
end

local M = setmetatable({
    base_track_state = base_track_state,
    gun_kick_state = gun_kick_state,
    main_track_states = setmetatable({
        idle = idle_state,
        reload = reload_state
    }, {__index = main_track_states}),
    INPUT_RELOAD_RETREAT = "sixgun_reload_retreat"
}, {__index = default})

function M:initialize(context)
    default.initialize(self, context)
    reload_state.need = 0
    reload_state.loaded = 0
end

return M
