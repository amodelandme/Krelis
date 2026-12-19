var builder = DistributedApplication.CreateBuilder(args);

builder.AddDotnetProject("api", "../Krelis.Api/Krelis.Api.csproj");

builder.Build().Run();
