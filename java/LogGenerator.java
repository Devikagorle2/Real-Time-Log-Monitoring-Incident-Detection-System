import java.io.FileWriter;
import java.io.IOException;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Random;

public class LogGenerator {
    private static final String LOG_FILE = "app.log";
    private static final DateTimeFormatter formatter = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");
    
    public static void main(String[] args) {
        Random random = new Random();
        
        System.out.println("Starting Log Generator...");
        System.out.println("Writing logs to: " + LOG_FILE);
        System.out.println("Press Ctrl+C to stop");
        
        while (true) {
            try {
                String timestamp = LocalDateTime.now().format(formatter);
                String logLevel = getRandomLogLevel(random);
                String message = getRandomMessage(random, logLevel);
                
                String logLine = String.format("[%s] %s: %s%n", timestamp, logLevel, message);
                
                FileWriter writer = new FileWriter(LOG_FILE, true);
                writer.write(logLine);
                writer.close();
                
                System.out.print(logLine);
                
                Thread.sleep(5000); // Wait 5 seconds
                
            } catch (InterruptedException e) {
                System.out.println("Log Generator stopped");
                break;
            } catch (IOException e) {
                System.err.println("Error writing to log file: " + e.getMessage());
            }
        }
    }
    
    private static String getRandomLogLevel(Random random) {
        // 70% INFO, 20% WARN, 10% ERROR
        int chance = random.nextInt(100);
        if (chance < 70) return "INFO";
        if (chance < 90) return "WARN";
        return "ERROR";
    }
    
    private static String getRandomMessage(Random random, String logLevel) {
        if (logLevel.equals("INFO")) {
            String[] messages = {
                "System Heartbeat OK",
                "User login successful",
                "Data sync completed",
                "Cache refreshed",
                "Backup completed successfully",
                "API request processed",
                "Session started"
            };
            return messages[random.nextInt(messages.length)];
        } else if (logLevel.equals("WARN")) {
            String[] messages = {
                "High memory usage detected",
                "Slow database query",
                "Connection pool near capacity",
                "Disk space low",
                "API rate limit approaching"
            };
            return messages[random.nextInt(messages.length)];
        } else {
            String[] messages = {
                "Database Connection Timeout",
                "Null Pointer Exception in payment module",
                "Authentication failed for user",
                "Critical: Service unavailable",
                "Memory overflow in worker thread",
                "File not found: config.json"
            };
            return messages[random.nextInt(messages.length)];
        }
    }
}
