import assert from 'node:assert/strict'
import { test } from 'node:test'
import { installDsh } from '../scripts/install.mjs'


test('installDsh registers and verifies the bundle in a web profile', () => {
  const calls = []
  const runner = (args) => {
    calls.push(args)
    return { status: 0, stdout: 'preset-qgis-kanyu mcp-qgis-kanyu QGISMCP', stderr: '' }
  }
  const result = installDsh({ profile: 'web', command: 'dsh', runner })
  assert.equal(calls[0][0], 'plugin')
  assert.deepEqual(calls[0].slice(1, 4), ['--profile', 'web', 'add'])
  assert.deepEqual(calls[1], ['--profile', 'web', '--dump-config'])
  assert.match(result.config, /QGISMCP/)
})

test('desktop profile requires the real Electron plugin manager', () => {
  let called = false
  assert.throws(() => installDsh({
    profile: 'desktop',
    command: 'dsh',
    runner: () => { called = true; return { status: 0, stdout: '', stderr: '' } },
  }), /Electron.*插件管理|Electron.*plugin manager/i)
  assert.equal(called, false)
})
