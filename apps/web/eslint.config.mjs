import next from "eslint-config-next/core-web-vitals"
import ts from "eslint-config-next/typescript"
export default [...next,...ts,{ignores:["src/lib/api/schema.ts"]},{rules:{"@next/next/no-img-element":"off"}}]
