package org.islamglobal.preparation;

import android.app.Activity;
import android.os.Bundle;
import android.os.Build;
import android.graphics.Color;
import android.graphics.Typeface;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** Native preparation screen; no WebView, network, storage or external services. */
public final class MainActivity extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(8,36,25));
        getWindow().setNavigationBarColor(Color.rgb(8,36,25));
        final ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        final LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(24), dp(28), dp(24), dp(28));
        content.setBackgroundColor(Color.rgb(245,242,234));
        content.setLayoutDirection(View.LAYOUT_DIRECTION_LOCALE);
        content.addView(text(R.string.app_name, 15, true, false));
        content.addView(text(R.string.heading, 32, true, true));
        content.addView(text(R.string.lead, 18, false, false));
        content.addView(text(R.string.preparation, 17, true, false));
        content.addView(text(R.string.principles, 16, false, false));
        scroll.addView(content);
        setContentView(scroll);
    }
    private TextView text(int id, int sp, boolean bold, boolean heading) {
        TextView t = new TextView(this);
        t.setText(id);
        t.setTextSize(sp);
        t.setTextColor(Color.rgb(8,36,25));
        t.setPadding(0, 0, 0, dp(18));
        t.setTextDirection(View.TEXT_DIRECTION_LOCALE);
        t.setLineSpacing(dp(3), 1.05f);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        if (heading && Build.VERSION.SDK_INT >= 28) t.setAccessibilityHeading(true);
        return t;
    }
    private int dp(float value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
