-- Convierte los modelos importados en moldes del juego. Pegar en la Command Bar de Studio, con la partida PARADA.
-- Antes: importar los .glb y dejar cada modelo suelto en Workspace con el id como nombre (tung, ballerina, tralalero, chimpanzini, patapim, bombardiro).
-- El molde antiguo no se borra: pasa a ServerStorage.BrainrotsAntiguos. El modelo importado se queda en Workspace; quitarlo al terminar.
local IDS = { "ballerina" } -- empezar por uno; luego añadir los demás
local GIRO = 0 -- la cara del molde tiene que mirar a +Z. Si en Play anda de espaldas, poner 180 y repetir

local SS = game:GetService("ServerStorage")
assert(not game:GetService("RunService"):IsRunning(), "Para la partida antes")
local moldes = assert(SS:FindFirstChild("Brainrots"), "Falta ServerStorage.Brainrots")
local antiguos = SS:FindFirstChild("BrainrotsAntiguos") or Instance.new("Folder")
antiguos.Name = "BrainrotsAntiguos"
antiguos.Parent = SS

for _, id in ipairs(IDS) do
	local origen = workspace:FindFirstChild(id)
	local piezas = {}
	if origen then
		for _, x in ipairs(origen:GetDescendants()) do if x:IsA("MeshPart") then table.insert(piezas, x) end end
		if origen:IsA("MeshPart") then table.insert(piezas, origen) end
	end
	if #piezas == 0 then warn(id .. ": no hay MeshPart en Workspace." .. id) continue end

	-- caja que ocupa todo, ya girado
	local giro = CFrame.Angles(0, math.rad(GIRO), 0)
	local lo, hi = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, p in ipairs(piezas) do
		local c = giro * p.CFrame
		local r, u, l, s = c.RightVector, c.UpVector, c.LookVector, p.Size / 2
		local m = Vector3.new(
			math.abs(r.X) * s.X + math.abs(u.X) * s.Y + math.abs(l.X) * s.Z,
			math.abs(r.Y) * s.X + math.abs(u.Y) * s.Y + math.abs(l.Y) * s.Z,
			math.abs(r.Z) * s.X + math.abs(u.Z) * s.Y + math.abs(l.Z) * s.Z)
		lo, hi = lo:Min(c.Position - m), hi:Max(c.Position + m)
	end
	local tam, centro = hi - lo, (lo + hi) / 2
	local k = math.min(7.6 / tam.Y, 9 / tam.X, 9.6 / tam.Z) -- los mismos topes de tamaño que los personajes actuales

	local caja = Instance.new("Part")
	caja.Name, caja.Size, caja.CFrame = id, tam * k, CFrame.new()
	caja.Transparency, caja.Anchored = 1, true
	caja.CanCollide, caja.CanTouch, caja.CanQuery, caja.CastShadow = false, false, false, false
	caja:SetAttribute("Rig", id)
	caja:SetAttribute("Alto", caja.Size.Y)
	caja:SetAttribute("Escala", caja.Size.Y / 8) -- en Futbolistas las medidas van para un cuerpo de 8 de alto
	for i, p in ipairs(piezas) do
		local n = p:Clone()
		for _, x in ipairs(n:GetDescendants()) do if not x:IsA("SurfaceAppearance") then x:Destroy() end end
		local c = giro * p.CFrame
		n.Name = "Pieza" .. i
		n.Size = p.Size * k
		n.CFrame = CFrame.new((c.Position - centro) * k) * c.Rotation
		n.Anchored, n.CanCollide, n.CanTouch, n.CanQuery, n.Massless = false, false, false, false, true
		n.Parent = caja
		local m = Instance.new("Motor6D")
		m.Name, m.Part0, m.Part1, m.C0 = n.Name, caja, n, n.CFrame
		m.Parent = caja
	end
	caja:SetAttribute("Motores", #piezas)

	local viejo = moldes:FindFirstChild(id)
	if viejo then
		if antiguos:FindFirstChild(id) then viejo:Destroy() else viejo.Parent = antiguos end -- el original solo se guarda la primera vez
	end
	caja.Parent = moldes
	print(id, "listo:", #piezas, "piezas, caja", caja.Size)
end
