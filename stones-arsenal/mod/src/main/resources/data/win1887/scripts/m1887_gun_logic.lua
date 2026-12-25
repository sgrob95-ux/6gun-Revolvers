-- Lever action, shells loaded one at a time. Times in script_param are seconds and match the animation file.
-- param.twin: the akimbo pair, which counts all its shells in the magazine.
local M = {}

function M.shoot(api)
    api:shootOnce(api:isShootingNeedConsumeAmmo())
end

function M.start_bolt(api)
    return true
end

function M.tick_bolt(api)
    local param = api:getScriptParams()
    local time = api:getBoltTime()
    if (time < param.bolt_feed * 1000) then
        return true
    end
    if (not api:hasAmmoInBarrel() and api:removeAmmoFromMagazine(1) ~= 0) then
        api:setAmmoInBarrel(true)
    end
    return time < param.bolt * 1000
end

-- Reload timeline: the action opens (a live shell comes out and goes back in first), one loop per shell, a spin shuts the action.
-- The pair fills the first gun, trades hands (swap) and fills the second. Shell k starts at startOf(cache, k), counting from 0.
local function startOf(cache, k)
    local swapped = cache.swap > 0 and k >= cache.first
    return cache.intro + k * cache.loop + (swapped and cache.swap or 0)
end

local function endOf(cache, k)
    return startOf(cache, k) + cache.loop
end

function M.start_reload(api)
    local param = api:getScriptParams()
    local cache = { need = api:getNeededAmmoAmount(), loaded = 0, finish_at = -1, loop = param.loop * 1000, swap = 0 }
    local live
    if (param.twin) then
        -- shells are shared out evenly, an odd one sits in the right gun; the state machine counts the same way
        local ammo, half = api:getAmmoAmount(), (api:getAmmoAmount() + cache.need) / 2
        local right, left = math.ceil(ammo / 2), math.floor(ammo / 2)
        cache.first = half - right
        live = (cache.first > 0 and right or left) > 0
        if (cache.first > 0) then
            cache.swap = (left > 0 and param.swap_loaded or param.swap_empty) * 1000
        end
    else
        live = api:hasAmmoInBarrel()
        if (not live) then
            cache.need = cache.need + 1
        end
        cache.first = cache.need
    end
    cache.intro = (live and param.intro_loaded or param.intro_empty) * 1000
    api:cacheScriptData(cache)
    return true
end

local function loadOne(api)
    if (api:isReloadingNeedConsumeAmmo() and api:consumeAmmoFromPlayer(1) < 1) then
        return false
    end
    if (api:getScriptParams().twin or api:hasAmmoInBarrel()) then
        api:putAmmoInMagazine(1)
    else
        api:setAmmoInBarrel(true) -- the first shell of an empty gun ends up in the chamber
    end
    return true
end

function M.tick_reload(api)
    local cache = api:getCachedScriptData()
    if (cache == nil) then
        return NOT_RELOADING, -1
    end
    local param = api:getScriptParams()
    local feed, ending = param.loop_feed * 1000, param.ending * 1000
    local time = api:getReloadTime()

    while (cache.loaded < cache.need and time >= startOf(cache, cache.loaded) + feed
        and (cache.finish_at < 0 or endOf(cache, cache.loaded) <= cache.finish_at + 1)) do
        if (not loadOne(api)) then
            cache.need = cache.loaded
            break
        end
        cache.loaded = cache.loaded + 1
        if (not api:hasAmmoToConsume()) then
            cache.need = cache.loaded
        end
    end
    if (cache.finish_at < 0 and cache.loaded >= cache.need) then
        cache.finish_at = cache.loaded > 0 and endOf(cache, cache.loaded - 1) or cache.intro
    end
    api:cacheScriptData(cache)

    if (cache.finish_at < 0) then
        return TACTICAL_RELOAD_FEEDING, math.max(1, endOf(cache, cache.need - 1) - time)
    elseif (time < cache.finish_at) then
        return TACTICAL_RELOAD_FEEDING, cache.finish_at - time
    elseif (time < cache.finish_at + ending) then
        return TACTICAL_RELOAD_FINISHING, cache.finish_at + ending - time
    end
    return NOT_RELOADING, -1
end

-- Cancelled: finish the step that has started (a shell in hand still goes in), then spin the action shut.
function M.interrupt_reload(api)
    local cache = api:getCachedScriptData()
    if (cache == nil or cache.finish_at >= 0) then
        return
    end
    local time = api:getReloadTime()
    cache.finish_at = endOf(cache, cache.need - 1)
    for k = 0, cache.need - 1 do
        if (time <= startOf(cache, k)) then
            cache.finish_at = startOf(cache, k)
            break
        elseif (time <= endOf(cache, k)) then
            cache.finish_at = endOf(cache, k)
            break
        end
    end
    api:cacheScriptData(cache)
end

return M
