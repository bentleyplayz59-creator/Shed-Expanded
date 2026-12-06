using Microsoft.Xna.Framework;
using StardewModdingAPI;
using StardewModdingAPI.Events;
using StardewValley.GameData.Buildings;

namespace BentleyPlayz.ShedExpanded;

internal sealed class ModEntry : Mod
{
    private const string BuildingId = "BentleyPlayz.ShedExpanded";
    private string? textureAssetKey;

    public override void Entry(IModHelper helper)
    {
        this.textureAssetKey = helper.ModContent.GetInternalAssetName("content/ShedExpanded.png").Name;
        helper.Events.Content.AssetRequested += this.OnAssetRequested;
        this.Monitor.Log("Shed Expanded prototype loaded. Building footprint: 9 x 5 tiles.", LogLevel.Info);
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
                    Description = "A larger shed with extra room for decorating.",
                    Texture = this.textureAssetKey!,
                    Builder = "Robin",
                    BuildDays = 2,
                    BuildCost = 0,
                    Size = new Point(9, 5),
                    HumanDoor = new Point(4, 4),
                    CollisionMap = "XXXXXXXXX\nXXXXXXXXX\nXXXXXXXXX\nXXXXXXXXX\nXXXXOXXXX",
                    IndoorMap = "Shed2",
                    IndoorMapType = "StardewValley.Shed"
                };
            });
        }
    }
}
