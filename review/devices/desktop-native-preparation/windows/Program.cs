using System.Globalization;
using System.Reflection;
using System.Text.Json;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Automation;
namespace IslamGlobal;
internal static class Program
{
    [STAThread]
    static int Main(string[] args)
    {
        using var stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("Holding.json");
        if (stream is null) return 1;
        var all = JsonSerializer.Deserialize<Dictionary<string, Dictionary<string,string>>>(stream);
        if (all is null) return 1;
        string[] keys = ["heading", "lead", "preparation", "principles"];
        if (args.SequenceEqual(new[] {"--self-test"}))
            return new[] {"en","tr","ar"}.All(lang => all.TryGetValue(lang, out var d) && keys.All(k => d.TryGetValue(k,out var v) && !string.IsNullOrWhiteSpace(v))) ? 0 : 1;
        var lang = CultureInfo.CurrentUICulture.TwoLetterISOLanguageName;
        if (!all.TryGetValue(lang, out var copy)) { lang = "en"; copy = all[lang]; }
        var panel = new StackPanel { MaxWidth = 680, Margin = new Thickness(24),
            FlowDirection = lang == "ar" ? FlowDirection.RightToLeft : FlowDirection.LeftToRight };
        TextBlock Add(string text, double scale, bool heading)
        {
            var block = new TextBlock { Text = text, TextWrapping = TextWrapping.Wrap,
                FontSize = SystemFonts.MessageFontSize * scale, Margin = new Thickness(0,0,0,18),
                FontWeight = heading ? FontWeights.Bold : FontWeights.Normal };
            if (heading) AutomationProperties.SetHeadingLevel(block, AutomationHeadingLevel.Level1);
            panel.Children.Add(block);
            return block;
        }
        Add("ISLAMGLOBAL",1.1,true);
        Add(copy["heading"],1.8,true);
        Add(copy["lead"],1.2,false);
        Add(copy["preparation"],1.2,false);
        Add(copy["principles"],1,false);
        var scroll = new ScrollViewer { Content = panel, VerticalScrollBarVisibility = ScrollBarVisibility.Auto,
            HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled, Focusable = true };
        AutomationProperties.SetName(scroll,copy["heading"]);
        var window = new Window { Title = "ISLAMGLOBAL", Content = scroll,
            Width = 760, Height = 620, MinWidth = 320, MinHeight = 240 };
        return new Application().Run(window);
    }
}
