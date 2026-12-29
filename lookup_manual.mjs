// Node.js 18+. Get public records without installing packages or downloading files.
const args = process.argv.slice(2);
const byNumber = args[0] === "--pnc";
const field = byNumber ? "pnc" : "model";
const input = args.slice(byNumber ? 1 : 0).join(" ").trim();
const code = byNumber ? input.replaceAll(" ", "") : input.toUpperCase();
if (!(byNumber ? /^[0-9]{9}$/ : /^[A-Z0-9][A-Z0-9._+-]{1,39}$/).test(code)) {
  console.error("Supply a model code or --pnc followed by a nine-digit product number.");
  process.exitCode = 2;
} else {
  const url = "https://api.operandi.cc/library/" + field + "/" + encodeURIComponent(code) + ".json";
  const headers = { "Accept": "application/json", "User-Agent": "Operandi-Manual-Lookup/2.0" };
  if (process.env.OPERANDI_MONITOR === "1") headers["X-Operandi-Monitor"] = "1";
  try {
    const response = await fetch(url, { headers, redirect: "error", signal: AbortSignal.timeout(15000) });
    if (response.status === 404) {
      console.log(JSON.stringify({ records: [], status: "not_found" }));
    } else {
      if (!response.ok) throw new Error("HTTP " + response.status);
      const data = await response.json();
      if (data.format !== "operandi.directory.1" || data.identifier !== code ||
          data.match_by !== field || !Array.isArray(data.records) || data.records.length !== data.listings) {
        throw new Error("Invalid lookup response");
      }
      const records = data.records.map(row => {
        if ((byNumber ? row.product_number : row.model) !== code) throw new Error("Identity mismatch");
        const packages = (row.packages ?? []).filter(file => {
          if (!["brand", "model", "product_number"].every(k => row[k] === file[k]) ||
              !/^[a-f0-9]{64}$/.test(file.sha256) ||
              file.url !== "https://operandi.cc/library/files/" + file.sha256 + ".opkg") {
            throw new Error("Invalid package association");
          }
          return file.expires_unix === undefined ||
            (Number.isSafeInteger(file.expires_unix) && file.expires_unix * 1000 > Date.now());
        });
        return { ...row, packages };
      });
      console.log(JSON.stringify({ records }, null, 2));
    }
  } catch (error) {
    console.error("Lookup failed. Coverage unknown.", error.message);
    process.exitCode = 1;
  }
}
