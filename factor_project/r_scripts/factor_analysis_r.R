#!/usr/bin/env Rscript

# Указываем путь к вашей пользовательской библиотеке (где лежат psych, ggplot2, GPArotation)
.libPaths(c("C:/Users/yevst/AppData/Local/R/win-library/4.6", .libPaths()))

# Загружаем пакеты
library(psych)
library(ggplot2)
library(GPArotation)

# Далее ваш код анализа...
args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 5) stop("Недостаточно аргументов")
input_csv <- args[1]
output_dir <- args[2]
rotation_method <- args[3]
fm_method <- args[4]
nfactors_input <- args[5]

plots_dir <- file.path(output_dir, "plots")
tables_dir <- file.path(output_dir, "tables")
dir.create(plots_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(tables_dir, recursive = TRUE, showWarnings = FALSE)

data <- read.csv(input_csv, header = TRUE)
data_clean <- na.omit(data)
if (nrow(data_clean) < 10) stop("Недостаточно наблюдений")
if (!all(sapply(data_clean, is.numeric))) stop("Все переменные должны быть числовыми")

sink(file.path(tables_dir, "kmo_bartlett.txt"))
print(KMO(data_clean))
print(cortest.bartlett(cor(data_clean), n = nrow(data_clean)))
sink()

if (nfactors_input == "auto") {
  pdf(file.path(plots_dir, "parallel_analysis.pdf"))
  fa_parallel <- fa.parallel(data_clean, fm = fm_method, fa = "fa", n.iter = 20)
  dev.off()
  nfactors <- fa_parallel$nfact
  if (is.null(nfactors) || nfactors < 1) nfactors <- 2
} else {
  nfactors <- as.numeric(nfactors_input)
}

fa_result <- fa(data_clean, nfactors = nfactors, rotate = rotation_method, fm = fm_method, scores = "regression")

loadings_matrix <- as.data.frame(unclass(fa_result$loadings))
loadings_matrix$item <- rownames(loadings_matrix)
write.csv(loadings_matrix, file.path(tables_dir, "factor_loadings.csv"), row.names = FALSE)

variance_explained <- data.frame(factor = paste0("MR", 1:nfactors),
                                 SS_loadings = fa_result$Vaccounted[1,],
                                 proportion_var = fa_result$Vaccounted[2,],
                                 cumulative_var = fa_result$Vaccounted[3,])
write.csv(variance_explained, file.path(tables_dir, "variance_explained.csv"), row.names = FALSE)

eigen_values <- eigen(cor(data_clean))$values
scree_data <- data.frame(component = 1:length(eigen_values), eigenvalue = eigen_values)
scree_plot <- ggplot(scree_data, aes(x = component, y = eigenvalue)) +
  geom_line() + geom_point() + geom_hline(yintercept = 1, linetype = "dashed", color = "red") +
  labs(title = "Scree Plot", x = "Factor Number", y = "Eigenvalue") + theme_minimal()
ggsave(file.path(plots_dir, "scree_plot.png"), scree_plot, width = 8, height = 6)

if (nfactors >= 2) {
  loadings_for_plot <- as.data.frame(fa_result$loadings[,1:2])
  colnames(loadings_for_plot) <- c("Factor1", "Factor2")
  loadings_for_plot$variable <- rownames(loadings_for_plot)
  loadings_plot <- ggplot(loadings_for_plot, aes(x = Factor1, y = Factor2, label = variable)) +
    geom_point() + geom_text(vjust = -0.5, size = 3) +
    geom_vline(xintercept = 0, linetype = "dashed") +
    geom_hline(yintercept = 0, linetype = "dashed") +
    labs(title = "Factor Loadings (first two factors)") + theme_minimal()
  ggsave(file.path(plots_dir, "loadings_plot.png"), loadings_plot, width = 8, height = 6)
}

saveRDS(fa_result, file = file.path(output_dir, "fa_result.rds"))
cat("Анализ успешно завершен. Результаты в", output_dir, "\n")