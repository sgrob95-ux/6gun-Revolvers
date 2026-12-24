-- Loading-gate reload: rounds go in one at a time and the reload can be cut short at any point.
-- All times in script_param are seconds and must match peacemaker.animation.json.
local M = {}

function M.shoot(api)
    api:shootOnce(api:isShootingNeedConsumeAmmo())
end

function M.start_reload(api)
    api:cacheScriptData({ need = api:getNeededAmmoAmount(), loaded = 0, finish_at = -1 })
    return true
end

function M.tick_reload(api)
    local cache = api:getCachedScriptData()
    if (cache == nil) then
        return NOT_RELOADING, -1
    end
    local param = api:getScriptParams()
    local intro, loop, feed, ending = param.intro * 1000, param.loop * 1000, param.feed * 1000, param.ending * 1000
    local time = api:getReloadTime()

    if (cache.finish_at < 0) then
        local has_ammo = api:hasAmmoToConsume()
        while (has_ammo and cache.loaded < cache.need and time >= intro + cache.loaded * loop + feed) do
            local taken = 1
            if (api:isReloadingNeedConsumeAmmo()) then
                taken = api:consumeAmmoFromPlayer(1)
            end
            if (taken < 1) then
                has_ammo = false
            else
                api:putAmmoInMagazine(1)
                cache.loaded = cache.loaded + 1
                has_ammo = api:hasAmmoToConsume()
            end
        end
        if (cache.loaded >= cache.need or not has_ammo) then
            -- let the current loading motion finish before the gate closes
            cache.finish_at = math.max(time, intro + cache.loaded * loop)
        end
        api:cacheScriptData(cache)
    end

    if (cache.finish_at < 0) then
        return TACTICAL_RELOAD_FEEDING, math.max(1, intro + cache.need * loop - time)
    end
    if (time < cache.finish_at) then
        return TACTICAL_RELOAD_FEEDING, cache.finish_at - time
    end
    if (time < cache.finish_at + ending) then
        return TACTICAL_RELOAD_FINISHING, cache.finish_at + ending - time
    end
    return NOT_RELOADING, -1
end

function M.interrupt_reload(api)
    local cache = api:getCachedScriptData()
    if (cache == nil) then
        return
    end
    local time = api:getReloadTime()
    if (cache.finish_at < 0 or cache.finish_at > time) then
        cache.finish_at = time
        api:cacheScriptData(cache)
    end
end

return M
