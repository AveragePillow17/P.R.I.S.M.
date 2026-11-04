import java.nio.file.*;
import java.io.*;
import java.time.*;
import app.freerouting.core.*;
import app.freerouting.management.HeadlessBoardManager;
import app.freerouting.io.specctra.SesWriter;
import app.freerouting.settings.sources.DefaultSettings;
import app.freerouting.autoroute.pipeline.BatchAutorouter;
import app.freerouting.analytics.FRAnalytics;

/** Local-only routing harness: enforce exclusions on the loaded board itself. */
public class ControlRouter {
  public static void main(String[] args) throws Exception {
    FRAnalytics.setEnabled(false);
    var job=new RoutingJob();
    job.setInput(args[0]);
    job.routerSettings=new DefaultSettings().getSettings();
    var manager=new HeadlessBoardManager(job);
    try(var input=Files.newInputStream(Path.of(args[0]))) {
      System.out.println("Read: "+manager.loadFromSpecctraDsn(input,null,null).getClass().getSimpleName());
    }
    job.board=manager.getRoutingBoard();
    if(job.board==null)throw new IllegalStateException("No board loaded");
    var s=job.routerSettings;
    s.setFanoutEnabled(false);s.setOptimizerEnabled(false);s.setMaxPasses(5);
    s.neckWidthUm=100.0;
    s.setLayerActive(1,false);s.setLayerActive(4,false);
    s.setLayerActive(0,true);s.setLayerActive(2,true);s.setLayerActive(3,true);s.setLayerActive(5,true);
    int selected=0;
    for(int i=0;i<job.board.rules.netClasses.count();i++) {
      var c=job.board.rules.netClasses.get(i);
      c.isIgnoredByAutorouter=!c.getName().equals("CONTROL_REVIEW");
      if(!c.isIgnoredByAutorouter)selected++;
      System.out.println("CLASS "+c.getName()+" ignored="+c.isIgnoredByAutorouter);
    }
    if(selected!=1)throw new IllegalStateException("Control class missing");
    job.startedAt=Instant.now();job.timeoutAt=Instant.now().plusSeconds(300);
    job.thread=new StoppableThread(){protected void threadAction(){}};
    Thread timer=new Thread(()->{try{Thread.sleep(300000);job.thread.requestStop();}catch(Exception e){}});timer.setDaemon(true);timer.start();
    new BatchAutorouter(job).runBatchLoop();
    try(var output=Files.newOutputStream(Path.of(args[1]))) {SesWriter.write(job.board,output,Path.of(args[0]).getFileName().toString());}
    System.out.println("Saved "+args[1]);
  }
}
