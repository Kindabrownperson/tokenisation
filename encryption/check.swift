import CryptoKit
import Foundation

let source = FileHandle.standardInput.readDataToEndOfFile()
let key = SymmetricKey(size: .bits256)
let wrong = SymmetricKey(size: .bits256)
var seen = Set<Data>()
func reject(_ data: Data, _ k: SymmetricKey) throws {
    let box = try AES.GCM.SealedBox(combined: data)
    do {
        _ = try AES.GCM.open(box, using: k)
        fatalError("Accepted invalid message")
    } catch CryptoKitError.authenticationFailure { return }
}
for _ in 0..<100 {
    let packet = try AES.GCM.seal(source, using: key).combined!
    precondition(packet.count == source.count + 28)
    precondition(seen.insert(packet.prefix(12)).inserted)
    let text = packet.base64EncodedString()
    let box = try AES.GCM.SealedBox(combined: Data(base64Encoded: text)!)
    let restored = try AES.GCM.open(box, using: key)
    precondition(restored == source)
    try reject(packet, wrong)
    for index in [0, 12, packet.count - 1] {
        var changed = packet
        changed[index] ^= 1
        try reject(changed, key)
    }
    print(text)
}
