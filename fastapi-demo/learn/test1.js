const debug = process.env.DEBUG ?? "false";
const maxRetries = process.env.MAX_RETRIES ?? "3";

console.log("===== DEBUG =====");

console.log("原始值:", JSON.stringify(debug));
console.log("原始类型:", typeof debug);
console.log("Boolean转换:", Boolean(debug));
console.log("正确转换:", debug === "true");

console.log("===== MAX_RETRIES =====");

console.log("原始值:", JSON.stringify(maxRetries));
console.log("原始类型:", typeof maxRetries);
console.log("Boolean转换:", Boolean(maxRetries));
console.log("Number转换:", Number(maxRetries));