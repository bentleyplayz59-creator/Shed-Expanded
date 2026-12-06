using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using StardewModdingAPI;
using StardewModdingAPI.Events;
using StardewValley.GameData.Buildings;

namespace BentleyPlayz.ShedExpanded;

internal sealed class ModEntry : Mod
{
    private const string BuildingId = "BentleyPlayz.ShedExpanded";
    private const string PaintDataValue = "Building/-45 -10/Roof/-20 5/Trim/-25 0";

    private string? textureAssetKey;
    private string? paintMaskAssetKey;

    public override void Entry(IModHelper helper)
    {
        string textureName = helper.ModContent.GetInternalAssetName("content/ShedExpanded.png").Name;
        this.textureAssetKey = textureName.EndsWith(".png", StringComparison.OrdinalIgnoreCase)
            ? textureName[..^4]
            : textureName;
        this.paintMaskAssetKey = this.textureAssetKey + "_PaintMask";

        helper.Events.Content.AssetRequested += this.OnAssetRequested;
        helper.Events.GameLoop.GameLaunched += this.OnGameLaunched;

        this.Monitor.Log(
            $"Shed Expanded loaded. Footprint: 9 x 5 tiles. Texture asset: '{this.textureAssetKey}'. Paint mask asset: '{this.paintMaskAssetKey}'.",
            LogLevel.Info
        );
    }

    private void OnAssetRequested(object? sender, AssetRequestedEventArgs e)
    {
        if (e.NameWithoutLocale.IsEquivalentTo("Data/Buildings"))
        {
            e.Edit(asset =>
            {
                var buildings = asset.AsDictionary<string, BuildingData>().Data;
                buildings[BuildingId] = new BuildingData
                {
                    Name = "Expanded Shed",
                    Description = "A wider shed with a continuous timber facade.",
                    Texture = this.textureAssetKey!,
                    Builder = "Robin",
                    BuildDays = 2,
                    BuildCost = 0,
                    Size = new Point(9, 5),
                    HumanDoor = new Point(4, 4),
                    CollisionMap = "XXXXXXXXX\nXXXXXXXXX\nXXXXXXXXX\nXXXXXXXXX\nXXXXXXXXX",
                    IndoorMap = "Shed2",
                    IndoorMapType = "StardewValley.Shed"
                };
            });
        }
        else if (e.NameWithoutLocale.IsEquivalentTo("Data/PaintData"))
        {
            e.Edit(asset =>
            {
                asset.AsDictionary<string, string>().Data[BuildingId] = PaintDataValue;
                this.Monitor.Log($"Registered Data/PaintData key '{BuildingId}': {PaintDataValue}", LogLevel.Info);
            });
        }
    }

    private void OnGameLaunched(object? sender, GameLaunchedEventArgs e)
    {
        try
        {
            var paintData = this.Helper.GameContent.Load<Dictionary<string, string>>("Data/PaintData");
            if (paintData.TryGetValue(BuildingId, out string? paintValue))
                this.Monitor.Log($"Paint-data lookup PASS for '{BuildingId}': {paintValue}", LogLevel.Info);
            else
                this.Monitor.Log($"Paint-data lookup FAILED: Data/PaintData has no '{BuildingId}' entry.", LogLevel.Error);

            Texture2D exterior = this.Helper.GameContent.Load<Texture2D>(this.textureAssetKey!);
            Texture2D mask = this.Helper.GameContent.Load<Texture2D>(this.paintMaskAssetKey!);

            if (exterior.Width != mask.Width || exterior.Height != mask.Height)
            {
                this.Monitor.Log(
                    $"Paint-mask size mismatch: exterior is {exterior.Width}x{exterior.Height}, mask is {mask.Width}x{mask.Height}.",
                    LogLevel.Error
                );
                return;
            }

            var pixels = new Color[mask.Width * mask.Height];
            mask.GetData(pixels);

            int walls = 0;
            int roof = 0;
            int trim = 0;
            foreach (Color pixel in pixels)
            {
                if (pixel == Color.Red)
                    walls++;
                else if (pixel == Color.Lime)
                    roof++;
                else if (pixel == Color.Blue)
                    trim++;
            }

            this.Monitor.Log(
                $"Paint-mask lookup PASS: '{this.paintMaskAssetKey}' ({mask.Width}x{mask.Height}); exact opaque markers: red/walls={walls}, lime/roof={roof}, blue/trim={trim}.",
                LogLevel.Info
            );

            if (walls == 0 || roof == 0 || trim == 0)
                this.Monitor.Log("Paint-mask validation FAILED: Stardew requires exact opaque Color.Red, Color.Lime, and Color.Blue pixels.", LogLevel.Error);
        }
        catch (Exception ex)
        {
            this.Monitor.Log(
                $"Paint asset validation FAILED. Texture='{this.textureAssetKey}', mask='{this.paintMaskAssetKey}'. {ex}",
                LogLevel.Error
            );
        }
    }
}
