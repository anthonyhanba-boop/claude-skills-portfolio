--!strict
local Config = {}
Config.MaxCoins = 1000
function Config.clamp(n: number): number
	return math.clamp(n, 0, Config.MaxCoins)
end
return Config
