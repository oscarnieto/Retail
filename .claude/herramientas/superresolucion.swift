// Amplía una foto ×4 con la superresolución de VideoToolbox (modelo de Apple).
// Uso: swift superres.swift <entrada> <salida.png>
// Si la entrada mide más de 1920 de ancho (límite del escalador), se reduce
// antes a 1920 con Lanczos.
import Foundation
import VideoToolbox
import CoreImage
import ImageIO

guard #available(macOS 26.0, *) else { print("macOS < 26"); exit(1) }
let args = CommandLine.arguments
guard args.count == 3 else { print("uso: superres <entrada> <salida.png>"); exit(1) }
let entrada = URL(fileURLWithPath: args[1]), salida = URL(fileURLWithPath: args[2])

let srgb = CGColorSpace(name: CGColorSpace.sRGB)!
let ctx = CIContext(options: [.workingColorSpace: CGColorSpace(name: CGColorSpace.extendedLinearSRGB)!, .cacheIntermediates: false])

guard var img = CIImage(contentsOf: entrada, options: [.applyOrientationProperty: true]) else { print("no se puede leer"); exit(1) }
img = img.transformed(by: CGAffineTransform(translationX: -img.extent.minX, y: -img.extent.minY))
let maxAncho: CGFloat = 1920
if img.extent.width > maxAncho {
    let f = CIFilter(name: "CILanczosScaleTransform")!
    f.setValue(img, forKey: kCIInputImageKey)
    f.setValue(maxAncho / img.extent.width, forKey: kCIInputScaleKey)
    f.setValue(1.0, forKey: kCIInputAspectRatioKey)
    img = f.outputImage!
}
let w = Int(img.extent.width.rounded(.down)), h = Int(img.extent.height.rounded(.down))
img = img.cropped(to: CGRect(x: 0, y: 0, width: w, height: h))

guard let conf = VTSuperResolutionScalerConfiguration(frameWidth: w, frameHeight: h, scaleFactor: 4, inputType: .image, usePrecomputedFlow: false, qualityPrioritization: .normal, revision: VTSuperResolutionScalerConfiguration.defaultRevision) else { print("tamaño no admitido: \(w) × \(h)"); exit(1) }
guard conf.configurationModelStatus == .ready else { print("modelo no listo: \(conf.configurationModelStatus.rawValue)"); exit(1) }

func buffer(_ attrs: [String: Any]) -> CVPixelBuffer {
    let fmt = (attrs[kCVPixelBufferPixelFormatTypeKey as String] as? [NSNumber])?.first?.uint32Value ?? kCVPixelFormatType_64RGBAHalf
    let bw = attrs[kCVPixelBufferWidthKey as String] as! Int, bh = attrs[kCVPixelBufferHeightKey as String] as! Int
    var a = attrs; a[kCVPixelBufferPixelFormatTypeKey as String] = fmt
    var pb: CVPixelBuffer?
    let r = CVPixelBufferCreate(nil, bw, bh, fmt, a as CFDictionary, &pb)
    precondition(r == kCVReturnSuccess, "CVPixelBufferCreate \(r)")
    return pb!
}
let src = buffer(conf.sourcePixelBufferAttributes), dst = buffer(conf.destinationPixelBufferAttributes)
ctx.render(img, to: src, bounds: CGRect(x: 0, y: 0, width: w, height: h), colorSpace: srgb)

let proc = VTFrameProcessor()
do { try proc.startSession(configuration: conf) } catch { print("sesión:", error); exit(1) }
guard let fs = VTFrameProcessorFrame(buffer: src, presentationTimeStamp: .zero),
      let fd = VTFrameProcessorFrame(buffer: dst, presentationTimeStamp: .zero),
      let p = VTSuperResolutionScalerParameters(sourceFrame: fs, previousFrame: nil, previousOutputFrame: nil, opticalFlow: nil, submissionMode: .random, destinationFrame: fd) else { print("parámetros"); exit(1) }
let sem = DispatchSemaphore(value: 0)
var fallo: Error?
proc.process(parameters: p) { _, err in fallo = err; sem.signal() }
sem.wait()
proc.endSession()
if let e = fallo { print("proceso:", e); exit(1) }

let out = CIImage(cvPixelBuffer: dst, options: [.colorSpace: srgb])
try! ctx.writePNGRepresentation(of: out, to: salida, format: .RGBA8, colorSpace: srgb)
print("\(args[1].split(separator: "/").suffix(2).joined(separator: "/")): \(w) × \(h) → \(Int(out.extent.width)) × \(Int(out.extent.height))")
