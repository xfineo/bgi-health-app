import http from 'node:http'
import { readFile, stat } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.dirname(fileURLToPath(import.meta.url))
const activityRoot = path.resolve(root, '../APP_activity_day/dist')
const args = process.argv.slice(2)
const option = (name, fallback) => {
  const index = args.indexOf(name)
  return index >= 0 && args[index + 1] ? args[index + 1] : fallback
}
const host = option('--host', process.env.HOST || '127.0.0.1')
const port = Number(option('--port', process.env.PORT || '7100'))
const types = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.glb': 'model/gltf-binary', '.md': 'text/plain; charset=utf-8',
}

const server = http.createServer(async (req, res) => {
  try {
    const pathname = decodeURIComponent(new URL(req.url, `http://${req.headers.host}`).pathname)
    const isActivityDay = pathname === '/activity-day' || pathname.startsWith('/activity-day/')
    const relative = pathname === '/' ? 'index.html' : pathname.replace(/^\/+/, '')
    const baseRoot = isActivityDay ? activityRoot : root
    const activityRelative = pathname === '/activity-day' || pathname === '/activity-day/' ? 'index.html' : pathname.slice('/activity-day/'.length)
    const filename = path.resolve(baseRoot, isActivityDay ? activityRelative : relative)
    if (!filename.startsWith(`${baseRoot}${path.sep}`)) {
      res.writeHead(403).end('Forbidden')
      return
    }
    const info = await stat(filename)
    if (!info.isFile()) throw new Error('Not a file')
    const body = await readFile(filename)
    res.writeHead(200, { 'Content-Type': types[path.extname(filename)] || 'application/octet-stream' })
    res.end(body)
  } catch {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' })
    res.end('Not found')
  }
})
server.listen(port, host, () => console.log(`APP_p002 available at http://${host}:${port}/`))
