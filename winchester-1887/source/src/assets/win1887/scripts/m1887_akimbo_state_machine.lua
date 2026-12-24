-- Two 1887s in one slot. Shots alternate right, left, right...; the gun that fired spin-cocks while the other one shoots.
local default = require("tacz_default_state_machine")
local GUN_KICK_TRACK_LINE = default.GUN_KICK_TRACK_LINE
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local MAIN_TRACK = default.MAIN_TRACK
local MUZZLE_TRACK = default.PARALLEL_TRACK_1
local SPIN_TRACK = { r = default.PARALLEL_TRACK_2, l = default.PARALLEL_TRACK_3 }
local SHELL_INDEX = { r = 0, l = 1 }
local EJECT_MS = 190 -- the action is open and the gun is already turning
local main_track_states = default.main_track_states

local function mainTrack(context)
    return context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK)
end

local function other(side)
    return (side == "r") and "l" or "r"
end

-- ---- shooting
local gun_kick_state = { next_side = "r", eject_at = {} }

function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        local side = gun_kick_state.next_side
        gun_kick_state.next_side = other(side)
        -- flash and bullet trail start at one muzzle marker: hold it on this gun, then ready it on the next one
        context:runAnimation("side_" .. side, context:getTrack(STATIC_TRACK_LINE, MUZZLE_TRACK), false, PLAY_ONCE_HOLD, 0)
        context:runAnimation("shoot_" .. side, context:findIdleTrack(GUN_KICK_TRACK_LINE, false), true, PLAY_ONCE_STOP, 0)
        context:runAnimation("spin_" .. side, context:getTrack(STATIC_TRACK_LINE, SPIN_TRACK[side]), false, PLAY_ONCE_STOP, 0)
        gun_kick_state.eject_at[side] = context:getCurrentTimestamp() + EJECT_MS
    end
    return nil
end

function gun_kick_state.update(this, context)
    for side, at in pairs(gun_kick_state.eject_at) do
        if (at >= 0 and context:getCurrentTimestamp() >= at) then
            context:popShellFrom(SHELL_INDEX[side])
            gun_kick_state.eject_at[side] = -1
        end
    end
end

-- ---- main track
local idle_state = setmetatable({}, {__index = main_track_states.idle})
local reload_state = { need = 0, loaded = 0, side = "r", down = false, stopping = false }

function idle_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        return this.main_track_states.idle -- the spent shell leaves later, in the middle of the spin
    end
    if (input == INPUT_RELOAD) then
        return this.main_track_states.reload
    end
    if (input == INPUT_INSPECT and context:getAimingProgress() < 1) then
        local name = (context:getAmmoCount() > 0) and "inspect" or "inspect_empty"
        context:runAnimation(name, mainTrack(context), false, PLAY_ONCE_STOP, 0.1)
        return this.main_track_states.inspect
    end
    return main_track_states.idle.transition(this, context, input)
end

function reload_state.entry(this, context)
    reload_state.need = context:getMaxAmmoCount() - context:getAmmoCount()
    reload_state.loaded = 0
    reload_state.side = "r" -- the hand that brings up the next shell
    reload_state.down = true -- is that hand at the belt
    reload_state.stopping = false
    context:runAnimation("reload_intro", mainTrack(context), false, PLAY_ONCE_HOLD, 0.05)
end

-- One shell per loop, hands taking turns. A cancelled reload finishes the spin it is in, the gun script does the same.
function reload_state.update(this, context)
    local track = mainTrack(context)
    if (not context:isHolding(track)) then
        return
    end
    if (reload_state.stopping or reload_state.loaded >= reload_state.need or not context:hasAmmoToConsume()) then
        context:trigger(this.INPUT_RELOAD_RETREAT)
        return
    end
    local last = reload_state.loaded + 1 >= reload_state.need
    context:runAnimation((last and "reload_last_" or "reload_loop_") .. reload_state.side, track, false, PLAY_ONCE_HOLD, 0)
    reload_state.loaded = reload_state.loaded + 1
    reload_state.side = other(reload_state.side)
    reload_state.down = not last
end

function reload_state.transition(this, context, input)
    if (input == INPUT_CANCEL_RELOAD) then
        reload_state.stopping = true
        return nil
    end
    if (input == this.INPUT_RELOAD_RETREAT) then
        local name = reload_state.down and ("reload_end_" .. other(reload_state.side)) or "reload_end"
        context:runAnimation(name, mainTrack(context), false, PLAY_ONCE_STOP, 0)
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
    INPUT_RELOAD_RETREAT = "m1887_akimbo_reload_retreat"
}, {__index = default})

function M:initialize(context)
    default.initialize(self, context)
    gun_kick_state.next_side = "r"
    gun_kick_state.eject_at = {}
    reload_state.need = 0
    reload_state.loaded = 0
    reload_state.stopping = false
end

return M
