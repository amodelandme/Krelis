namespace Krelis.Domain;

public static class SlopProbe
{
    public static void Run(Action action)
    {
        try { action(); }
        catch { }
    }
}
