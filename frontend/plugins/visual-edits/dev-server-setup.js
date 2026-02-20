

const fs = require("fs");
const path = require("path");
const express = require("express");

// ─────────────────────────────────────────────────────────────
// Helpers
// ─────────────────────────────────────────────────────────────

const EXTENSIONS = [".tsx", ".ts", ".jsx", ".js"];

function resolveSourceFile(source, frontendRoot) {
  let base;

  if (source.startsWith("@/")) {
    base = path.join(frontendRoot, "src", source.slice(2));
  } else if (source.startsWith("./") || source.startsWith("../")) {
    base = path.resolve(frontendRoot, "src", source);
  } else {
    return null;
  }

  for (const ext of EXTENSIONS) {
    const file = base.endsWith(ext) ? base : base + ext;
    if (fs.existsSync(file)) return file;
  }

  if (fs.existsSync(base) && fs.statSync(base).isDirectory()) {
    for (const ext of EXTENSIONS) {
      const indexFile = path.join(base, "index" + ext);
      if (fs.existsSync(indexFile)) return indexFile;
    }
  }

  return null;
}

function validateVariableEdit(change) {
  if (!change.variableName) {
    return { valid: false, error: "Missing variableName" };
  }

  if (change.newValue === undefined) {
    return { valid: false, error: "Missing newValue" };
  }

  if (typeof change.newValue === "string") {
    if (change.newValue.includes("${") || change.newValue.includes("`")) {
      return { valid: false, error: "Unsafe string value" };
    }
  }

  return { valid: true };
}

function findProperty(objectExpr, propName, t) {
  if (!t.isObjectExpression(objectExpr)) return null;

  return objectExpr.properties.find(
    (prop) =>
      t.isObjectProperty(prop) &&
      ((t.isIdentifier(prop.key) && prop.key.name === propName) ||
        (t.isStringLiteral(prop.key) && prop.key.value === propName)),
  );
}

function jsonToAst(value, t) {
  if (value === null) return t.nullLiteral();
  if (typeof value === "string") return t.stringLiteral(value);
  if (typeof value === "number") return t.numericLiteral(value);
  if (typeof value === "boolean") return t.booleanLiteral(value);

  if (Array.isArray(value)) {
    return t.arrayExpression(value.map((v) => jsonToAst(v, t)));
  }

  if (typeof value === "object") {
    return t.objectExpression(
      Object.entries(value).map(([k, v]) =>
        t.objectProperty(t.identifier(k), jsonToAst(v, t)),
      ),
    );
  }

  return t.nullLiteral();
}

// ─────────────────────────────────────────────────────────────
// Dev server setup
// ─────────────────────────────────────────────────────────────

function setupDevServer(config) {
  config.setupMiddlewares = (middlewares, devServer) => {
    if (!devServer) {
      throw new Error("webpack-dev-server not defined");
    }

    devServer.app.use(express.json());

    // ✅ Localhost-only CORS
    const isAllowedOrigin = (origin) => {
      if (!origin) return false;
      return /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin);
    };

    // ✅ Health check
    devServer.app.get("/ping", (_req, res) => {
      res.json({ status: "ok" });
    });

    // ✅ Local-only edit endpoint
    devServer.app.post("/edit-file", (req, res) => {
      const origin = req.get("Origin");
      if (origin && isAllowedOrigin(origin)) {
        res.header("Access-Control-Allow-Origin", origin);
        res.header("Access-Control-Allow-Headers", "Content-Type");
      }

      const { changes } = req.body;
      if (!Array.isArray(changes) || changes.length === 0) {
        return res.status(400).json({ error: "No changes provided" });
      }

      try {
        const parser = require("@babel/parser");
        const traverse = require("@babel/traverse").default;
        const generate = require("@babel/generator").default;
        const t = require("@babel/types");

        const frontendRoot = path.resolve(__dirname, "../..");
        const edits = [];

        for (const change of changes) {
          if (change.type !== "variableEdit") continue;

          const validation = validateVariableEdit(change);
          if (!validation.valid) continue;

          const targetFile =
            change.sourceFileAbs ||
            resolveSourceFile(change.sourceFile, frontendRoot);

          if (!targetFile || !fs.existsSync(targetFile)) continue;

          const code = fs.readFileSync(targetFile, "utf8");
          const ast = parser.parse(code, {
            sourceType: "module",
            plugins: ["jsx", "typescript"],
          });

          traverse(ast, {
            VariableDeclarator(pathNode) {
              if (
                t.isIdentifier(pathNode.node.id) &&
                pathNode.node.id.name === change.variableName
              ) {
                pathNode.node.init = jsonToAst(change.newValue, t);
                pathNode.stop();
              }
            },
          });

          const output = generate(ast, { retainLines: true }).code;
          fs.writeFileSync(targetFile, output, "utf8");

          edits.push({
            file: path.relative(frontendRoot, targetFile),
            variable: change.variableName,
          });
        }

        res.json({ status: "ok", edits });
      } catch (err) {
        res.status(500).json({ error: err.message });
      }
    });

    // ✅ Preflight
    devServer.app.options("/edit-file", (req, res) => {
      const origin = req.get("Origin");
      if (origin && isAllowedOrigin(origin)) {
        res.header("Access-Control-Allow-Origin", origin);
        res.header("Access-Control-Allow-Methods", "POST, OPTIONS");
        res.header("Access-Control-Allow-Headers", "Content-Type");
        return res.sendStatus(200);
      }
      res.sendStatus(403);
    });

    return middlewares;
  };

  return config;
}

module.exports = setupDevServer;