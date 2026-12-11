--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(ReplicatedStorage.Shared.Config)
local Missing = require(ReplicatedStorage.Shared.DoesNotExist)
local n: number = Config.clamp("ten")
local s: string = Config.MaxCoins
undefinedGlobalThing()
workspace.Part.Transparency = "half"
local unused = 5
wait(1)
