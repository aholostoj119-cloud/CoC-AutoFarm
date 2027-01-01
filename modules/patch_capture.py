import pathlib
import sys

root = pathlib.Path(sys.argv[1])
activity = root / "java/com/example/cocautofarm/MainActivity.kt"
source = activity.read_text()

if "SCREEN_CAPTURE_REQUEST" not in source:
    source = source.replace(
        "import android.widget.*",
        "import android.widget.*\nimport android.media.projection.MediaProjectionManager\nimport android.os.Build",
        1,
    )
    source = source.replace(
        '    private var currentTab = "Фарм"',
        '    private var currentTab = "Фарм"\n    private val SCREEN_CAPTURE_REQUEST = 4107
    private val NOTIFICATION_PERMISSION_REQUEST = 4108',
        1,
    )
    anchor = '        action("Открыть плавающую панель") {'
    insertion = '''        action("Включить распознавание экрана (OCR)") {
            if (Build.VERSION.SDK_INT >= 33 &&
                checkSelfPermission("android.permission.POST_NOTIFICATIONS") != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                requestPermissions(arrayOf("android.permission.POST_NOTIFICATIONS"), NOTIFICATION_PERMISSION_REQUEST)
                toast("Разреши уведомления, затем снова нажми включить OCR")
                return@action
            }
            val manager = getSystemService(MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
            startActivityForResult(manager.createScreenCaptureIntent(), SCREEN_CAPTURE_REQUEST)
        }
        action("Остановить распознавание экрана") {
            val stop = Intent(this, ScreenCaptureService::class.java).setAction(ScreenCaptureService.ACTION_STOP)
            startService(stop)
        }
'''
    if anchor not in source:
        raise SystemExit("Could not locate farm tab insertion point")
    source = source.replace(anchor, insertion + anchor, 1)
    callback = '''
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == SCREEN_CAPTURE_REQUEST) {
            if (resultCode == RESULT_OK && data != null) {
                val capture = Intent(this, ScreenCaptureService::class.java).apply {
                    putExtra(ScreenCaptureService.EXTRA_RESULT_CODE, resultCode)
                    putExtra(ScreenCaptureService.EXTRA_RESULT_DATA, data)
                }
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(capture) else startService(capture)
                toast("Разрешение получено: запускаю OCR")
            } else {
                toast("Захват экрана отменён")
            }
        }
    }
'''
    source = source.replace("    private fun toast(s: String)", callback + "\n    private fun toast(s: String)", 1)
    activity.write_text(source)

manifest = root / "AndroidManifest.xml"
xml = manifest.read_text()
if "android.permission.POST_NOTIFICATIONS" not in xml:
    xml = xml.replace(
        '<uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />',
        '<uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />\n'
        '    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />',
        1,
    )

if "FOREGROUND_SERVICE_MEDIA_PROJECTION" not in xml:
    xml = xml.replace(
        '<uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />',
        '<uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />\n'
        '    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />\n'
        '    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION" />',
        1,
    )
    xml = xml.replace(
        "</application>",
        '        <service android:name=".ScreenCaptureService" android:exported="false" '
        'android:foregroundServiceType="mediaProjection" />\n    </application>',
        1,
    )
    manifest.write_text(xml)

print("MediaProjection consent flow and foreground service manifest configured")
