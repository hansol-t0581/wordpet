#!/usr/bin/osascript -l JavaScript
// Generates a QR code PNG using macOS CoreImage (no dependencies), then
// verifies it by decoding with CIDetector and comparing to the input.
// Usage: osascript -l JavaScript scripts/gen_qr.js "<url>" "<output.png>"

ObjC.import("Foundation");
ObjC.import("CoreImage");
ObjC.import("AppKit");

function run(argv) {
  const url = argv[0];
  const outPath = argv[1];
  if (!url || !outPath) return "usage: gen_qr.js <url> <output.png>";

  const data = $.NSString.alloc.initWithUTF8String(url).dataUsingEncoding($.NSUTF8StringEncoding);
  const filter = $.CIFilter.filterWithName("CIQRCodeGenerator");
  filter.setValueForKey(data, "inputMessage");
  filter.setValueForKey("M", "inputCorrectionLevel");
  let image = filter.outputImage;

  // scale up so each module is ~14 px (crisp when printed)
  const scale = 14;
  image = image.imageByApplyingTransform($.CGAffineTransformMakeScale(scale, scale));

  const rep = $.NSBitmapImageRep.alloc.initWithCIImage(image);
  const png = rep.representationUsingTypeProperties($.NSBitmapImageFileTypePNG, $.NSDictionary.dictionary);
  const ok = png.writeToFileAtomically(outPath, true);
  if (!ok) return "ERROR: could not write " + outPath;

  // round-trip verification: decode what we just wrote
  const ciImage = $.CIImage.imageWithContentsOfURL($.NSURL.fileURLWithPath(outPath));
  const detector = $.CIDetector.detectorOfTypeContextOptions(
    $.CIDetectorTypeQRCode,
    $(),
    $.NSDictionary.dictionaryWithObjectForKey($.CIDetectorAccuracyHigh, $.CIDetectorAccuracy),
  );
  const features = detector.featuresInImage(ciImage);
  if (features.count === 0) return "ERROR: QR wrote but did not decode";
  const decoded = features.objectAtIndex(0).messageString.js;
  if (decoded !== url) return "ERROR: decoded mismatch: " + decoded;
  return "OK " + outPath + " decodes to: " + decoded;
}
