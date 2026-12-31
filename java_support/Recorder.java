import java.util.*;

/** Writes the inputs and the output of every call as one JSON line. */
class Recorder {
    static String json(Object value) {
        if (value == null) return "null";
        if (value instanceof Number || value instanceof Boolean) return value.toString();
        if (value instanceof Iterable) {
            StringJoiner list = new StringJoiner(",", "[", "]");
            for (Object item : (Iterable<?>) value) list.add(json(item));
            return list.toString();
        }
        StringBuilder text = new StringBuilder("\"");
        for (char c : value.toString().toCharArray()) {
            if (c == '"' || c == '\\') text.append('\\').append(c);
            else if (c < 32 || c > 126) text.append(String.format("\\u%04x", (int) c));
            else text.append(c);
        }
        return text.append('"').toString();
    }

    static String args(Object... values) {
        return json(Arrays.asList(values));
    }

    static void log(String args, Object output) {
        System.out.println("{\"args\":" + args + ",\"output\":" + json(output) + "}");
    }
}
