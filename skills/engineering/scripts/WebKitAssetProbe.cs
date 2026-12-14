// Optional Editor-only inspection. Use in a trusted, isolated Unity checkout.
using System;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace WebKitTools
{
    public static class WebKitAssetProbe
    {
        [Serializable]
        private sealed class Report
        {
            public string asset;
            public string guid;
            public int count;
            public string[] directDependencies;
        }

        public static void Inspect()
        {
            string[] args = Environment.GetCommandLineArgs();
            int index = Array.IndexOf(args, "-webkitAsset");
            if (index < 0 || index + 1 >= args.Length)
                throw new ArgumentException("Expected -webkitAsset Assets/path");
            string path = args[index + 1];
            if (!path.StartsWith("Assets/", StringComparison.Ordinal) || path.Contains("\\") ||
                Array.IndexOf(path.Split('/'), "..") >= 0 || !File.Exists(path))
                throw new ArgumentException("Expected one project asset file");
            string guid = AssetDatabase.AssetPathToGUID(path);
            if (String.IsNullOrEmpty(guid) || AssetDatabase.GUIDToAssetPath(guid) != path)
                throw new InvalidOperationException("Asset GUID did not resolve to the requested path");
            string[] dependencies = AssetDatabase.GetDependencies(path, false);
            Array.Sort(dependencies, StringComparer.Ordinal);
            int count = dependencies.Length;
            if (count > 50)
                Array.Resize(ref dependencies, 50);
            Debug.Log("WEBKIT_ASSET=" + JsonUtility.ToJson(new Report {
                asset = path, guid = guid, count = count, directDependencies = dependencies
            }));
        }
    }
}
