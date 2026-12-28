import { refit } from './refit.js'
self.onmessage = async ({ data }) => {
  const { seq, input, options } = data
  try {
    if (data.pack) {
      const { zipSync, strToU8 } = await import('./vendor/zip.js')
      const stream = zipSync(
        Object.fromEntries(Object.entries(data.pack).map(([key, text]) => [key, strToU8(text)])),
      )
      postMessage({ seq, stream }, [stream.buffer])
    } else postMessage({ seq, result: await refit(input, options) })
  } catch (e) {
    postMessage({ seq, error: e.message })
  }
}
